#target illustrator
// Run from File > Scripts > Other Script, or via the adjacent export-ai.ps1.
(function (batch) {
    var root = new File($.fileName).parent;
    var target = local("boards.ai"), logFile = local("ai-export.log");
    var doc = null, log = [], fonts = {}, result, stage = "input";
    var oldUnits = app.coordinateSystem, oldUI = app.userInteractionLevel;
    var expected = {text:0, path:0, image:0};
    function local(path) { return new File(root.fsName + "/" + path); }
    function check(ok, message) { if (!ok) throw new Error(message); }

    // Standalone ExtendScript often lacks JSON. Read data only, never JS expressions.
    function parse(source) {
        var i = 0, escapes = {'"':'"', '\\':'\\', '/':'/', 'b':'\b', 'f':'\f', 'n':'\n', 'r':'\r', 't':'\t'};
        function invalid() { throw new Error("Invalid JSON at offset " + i); }
        function skip() { while (i < source.length && /[ \t\r\n]/.test(source.charAt(i))) i++; }
        function str() {
            if (source.charAt(i++) !== '"') invalid();
            var out = "", c, hex;
            while (i < source.length) {
                c = source.charAt(i++);
                if (c === '"') return out;
                if (c === '\\') {
                    c = source.charAt(i++);
                    if (c === "u") {
                        hex = source.substr(i, 4);
                        if (!/^[0-9a-fA-F]{4}$/.test(hex)) invalid();
                        out += String.fromCharCode(parseInt(hex, 16));
                        i += 4;
                    } else if (escapes.hasOwnProperty(c)) out += escapes[c];
                    else invalid();
                } else if (c.charCodeAt(0) < 32) invalid();
                else out += c;
            }
            invalid();
        }
        function value(depth) {
            if (depth > 64) invalid();
            skip();
            var c = source.charAt(i), obj, key, end, part, n;
            if (c === '"') return str();
            if (c === "{" || c === "[") {
                obj = c === "{" ? {} : [];
                end = c === "{" ? "}" : "]";
                i++; skip();
                if (source.charAt(i) === end) { i++; return obj; }
                while (true) {
                    if (c === "{") {
                        key = str();
                        if (key === "__proto__" || key === "constructor" || key === "prototype" ||
                            key === "hasOwnProperty" || obj.hasOwnProperty(key)) invalid();
                        skip();
                        if (source.charAt(i++) !== ":") invalid();
                        obj[key] = value(depth + 1);
                    } else obj.push(value(depth + 1));
                    skip();
                    if (source.charAt(i) === end) { i++; return obj; }
                    if (source.charAt(i++) !== ",") invalid();
                    skip();
                }
            }
            if (source.substr(i, 4) === "null") { i += 4; return null; }
            if (source.substr(i, 4) === "true") { i += 4; return true; }
            if (source.substr(i, 5) === "false") { i += 5; return false; }
            part = /^-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?/.exec(source.substr(i, 128));
            if (!part) invalid();
            i += part[0].length;
            n = Number(part[0]);
            if (!isFinite(n)) invalid();
            return n;
        }
        var data = value(0);
        skip();
        if (i !== source.length) invalid();
        return data;
    }
    function readScene() {
        var f = local("scene.json"), raw;
        f.encoding = "UTF-8";
        check(f.open("r"), "Cannot open scene.json");
        try { raw = f.read(); } finally { f.close(); }
        var s = parse(raw.replace(/^\uFEFF/, ""));
        check(s && s.version === 1 && s.boards instanceof Array && s.boards.length === 4 &&
              s.layers instanceof Array && s.layers.length, "Expected scene v1, four boards and named layers");
        if (s.scale === undefined) s.scale = 1;
        check(s.scale > 0 && s.width > 0 && s.height > 0, "Invalid scene size");
        return s;
    }
    function rgb(hex) {
        check(/^#[0-9a-fA-F]{6}$/.test(hex), "Invalid RGB color " + hex);
        var c = new RGBColor();
        c.red = parseInt(hex.substr(1,2), 16);
        c.green = parseInt(hex.substr(3,2), 16);
        c.blue = parseInt(hex.substr(5,2), 16);
        return c;
    }
    function font(name) {
        var key = "$" + name, names = [name, "MicrosoftYaHei", "PingFangSC-Regular", "AdobeSongStd-Light", "ArialMT"];
        if (fonts[key]) return fonts[key];
        for (var i = 0; i < names.length; i++) {
            try {
                var f = app.textFonts.getByName(names[i]);
                if (f) {
                    if (f.name !== name) log.push("WARNING font substitution: " + name + " -> " + f.name);
                    fonts[key] = f;
                    return f;
                }
            } catch (ignored) {}
        }
        throw new Error("No available font for " + name);
    }
    function group(parent, name) {
        var g = parent.groupItems.add();
        g.name = name;
        return g;
    }
    function draw(parent, a, left, top, k) {
        var x = left + a.x*k, y = top - a.y*k, w = a.w*k, h = a.h*k, obj, i;
        if (a.type === "image") {
            check(typeof a.file === "string" && /^assets\/[^\\\/:%*?"<>|\x00-\x1F]+\.(png|jpe?g)$/i.test(a.file),
                  "Image must be a local PNG or JPEG in assets/: " + a.file);
            var file = local(a.file);
            check(file.exists && !file.alias, "Image missing or aliased: " + a.file);
            obj = doc.placedItems.add();
            obj.file = file;
            obj.move(parent, ElementPlacement.PLACEATBEGINNING);
            obj.name = a.name;
            obj.width = w; obj.height = h;
            obj.position = [x,y];
            obj.embed(); // replaces the placed item with a native embedded raster
            expected.image++;
            return;
        }
        if (a.type === "text") {
            obj = parent.textFrames.pointText([x,y]);
            obj.contents = a.text;
            obj.name = a.name;
            var attr = obj.textRange.characterAttributes;
            attr.textFont = font(a.font);
            attr.size = a.size*k;
            attr.fillColor = rgb(a.fill);
            expected.text++;
            return;
        }
        var paths = parent.pathItems;
        if (a.type === "rect") {
            var r = Math.min((a.r || 0)*k, w/2, h/2);
            obj = r > 0 ? paths.roundedRectangle(y,x,w,h,r,r) : paths.rectangle(y,x,w,h);
        } else if (a.type === "ellipse") {
            obj = paths.ellipse(y,x,w,h);
        } else if (a.type === "poly") {
            var points = [];
            for (i = 0; i < a.points.length; i++)
                points.push([left+a.points[i][0]*k, top-a.points[i][1]*k]);
            obj = paths.add();
            obj.setEntirePath(points);
            obj.closed = !!a.closed;
        } else throw new Error("Unknown item type: " + a.type);
        obj.name = a.name;
        obj.filled = a.fill !== "none";
        if (obj.filled) obj.fillColor = rgb(a.fill);
        obj.stroked = !!a.stroke && a.stroke !== "none" && a.sw !== 0;
        if (obj.stroked) {
            obj.strokeColor = rgb(a.stroke);
            obj.strokeWidth = (a.sw === undefined ? 1 : a.sw)*k;
        }
        expected.path++;
    }
    function build(s) {
        var w = s.width*s.scale, h = s.height*s.scale, gap = 36, total = w*4 + gap*3;
        check(total < 16348 && h < 16348, "Source exceeds standard Illustrator canvas. Reduce scale.");
        doc = app.documents.add(DocumentColorSpace.RGB, total, h);
        var origin = doc.artboards[0].artboardRect, layers = {}, layer, name, b, l, j;
        for (l = 0; l < s.layers.length; l++) {
            name = s.layers[l];
            check(typeof name === "string" && name.length && !layers["$"+name], "Invalid layer: " + name);
            layer = l === 0 ? doc.layers[0] : doc.layers.add();
            layer.name = name;
            layers["$"+name] = layer;
        }
        for (b = 0; b < s.boards.length; b++) {
            var board = s.boards[b], left = origin[0] + b*(w+gap), top = origin[1];
            var rect = [left, top, left+w, top-h];
            if (b === 0) doc.artboards[0].artboardRect = rect;
            else doc.artboards.add(rect);
            doc.artboards[b].name = board.name;
            var parents = {}, blocks = {};
            for (j = 0; j < board.items.length; j++) {
                var a = board.items[j], key = "$"+a.layer;
                stage = board.name + " / " + a.layer + " / " + a.name;
                check(layers[key], "Unknown layer " + a.layer);
                if (!parents[key]) parents[key] = group(layers[key], board.name);
                // One subgroup per contiguous run preserves stacking even for repeated labels.
                if (!a.group) blocks[key] = null;
                else if (!blocks[key] || blocks[key].name !== a.group)
                    blocks[key] = group(parents[key], a.group);
                draw(blocks[key] || parents[key], a, left, top, s.scale);
            }
        }
        doc.artboards.setActiveArtboardIndex(0);
        doc.selection = null;
    }
    function verify(s) {
        check(doc.artboards.length === 4 && doc.layers.length === s.layers.length, "Missing boards or layers");
        for (var i = 0; i < s.layers.length; i++)
            check(doc.layers[s.layers.length - 1 - i].name === s.layers[i], "Layer mismatch: " + s.layers[i]);
        for (var b = 0; b < s.boards.length; b++) {
            var rect = doc.artboards[b].artboardRect;
            check(Math.abs(rect[2] - rect[0] - s.width*s.scale) < 0.05 &&
                  Math.abs(rect[1] - rect[3] - s.height*s.scale) < 0.05, "Wrong size on board " + (b+1));
        }
        log.push("Reopened: boards=4 layers=" + doc.layers.length + " groups=" + doc.groupItems.length +
                 " liveText=" + doc.textFrames.length + " paths=" + doc.pathItems.length +
                 " embeddedRasters=" + doc.rasterItems.length + " linkedItems=" + doc.placedItems.length);
        check(doc.textFrames.length === expected.text && doc.pathItems.length >= expected.path &&
              doc.rasterItems.length >= expected.image && doc.placedItems.length === 0, "Object counts changed");
        // Edit only this re-opened test instance. Close without saving any probe changes.
        if (expected.text) {
            var t = doc.textFrames[0];
            t.contents = "IP 123";
            check(t.contents === "IP 123", "Live text probe failed");
            log.push("Live text edit: OK");
        }
        if (expected.path) {
            var p = doc.pathItems[0], old = p.left;
            p.left = old + 1;
            check(Math.abs(p.left - old - 1) < 0.05, "Path probe failed");
            log.push("Path edit: OK");
        }
        if (expected.image) {
            var raster = doc.rasterItems[0], x = raster.left;
            raster.left = x + 1;
            check(raster.embedded && Math.abs(raster.left - x - 1) < 0.05, "Embedded image probe failed");
            log.push("Embedded image move: OK");
        }
    }
    function proofs(s) {
        var opts = new ExportOptionsPNG24();
        opts.artBoardClipping = true;
        opts.antiAliasing = true;
        opts.transparency = false;
        opts.horizontalScale = opts.verticalScale = Math.min(776, 90000/(s.width*s.scale));
        for (var b = 0; b < 4; b++) {
            var file = local("ai-proof-0" + (b+1) + ".png");
            if (file.exists) { log.push("WARNING skipped existing proof " + file.name); continue; }
            doc.artboards.setActiveArtboardIndex(b);
            doc.exportFile(file, ExportType.PNG24, opts);
            check(file.exists && file.length > 0, "Proof missing: " + file.name);
        }
    }
    try {
        check(!target.exists, "boards.ai already exists. Please export to a new folder.");
        var scene = readScene();
        app.coordinateSystem = CoordinateSystem.DOCUMENTCOORDINATESYSTEM;
        app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
        log.push("Illustrator " + app.version + " / " + new Date());
        stage = "new document";
        build(scene);
        stage = "native save";
        var pending = local("boards.pending." + new Date().getTime() + ".ai");
        check(!pending.exists, "Pending file already exists");
        var opts = new IllustratorSaveOptions();
        opts.pdfCompatible = true;
        opts.compressed = true;
        doc.saveAs(pending, opts);
        doc.close(SaveOptions.DONOTSAVECHANGES);
        doc = null;
        check(pending.exists && pending.length > 0, "Empty native save");
        stage = "native reopen";
        doc = app.open(pending);
        try { proofs(scene); }
        catch (proofError) { log.push("WARNING proofs: " + proofError); }
        verify(scene);
        doc.close(SaveOptions.DONOTSAVECHANGES);
        doc = null;
        stage = "publish";
        check(!target.exists && pending.rename("boards.ai") && target.exists, "Could not publish " + pending.fsName);
        result = "OK " + target.fsName;
    } catch (e) {
        result = "ERROR " + stage + " (line " + e.line + ") " + String(e);
    } finally {
        if (doc) { try { doc.close(SaveOptions.DONOTSAVECHANGES); } catch (ignored) {} }
        app.coordinateSystem = oldUnits;
        app.userInteractionLevel = oldUI;
    }
    log.push(result);
    logFile.encoding = "UTF-8";
    if (logFile.open("w")) {
        logFile.write(log.join("\n") + "\n");
        logFile.close();
    }
    if (!batch) alert(log.join("\n"));
    return result;
})(typeof arguments !== "undefined" && arguments.length > 0 && arguments[0] === "ip-boards-batch");
