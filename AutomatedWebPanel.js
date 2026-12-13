(() => {
    if (window.AutomatedWebPanel) return;

    const find = (by, value) => {
        if (!["id", "name", "css", "xpath"].includes(by)) {
            throw new Error(`Unknown locator: ${by}`);
        }
        try {
            switch (by) {
                case "id":
                    return document.getElementById(value);
                case "name":
                    return document.querySelector(`[name="${CSS.escape(value)}"]`);
                case "css":
                    return document.querySelector(value);
                case "xpath":
                    return document.evaluate(value, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
            }
        } catch {
            return null;
        }
    };

    const findAll = (by, value) => {
        try {
            switch (by) {
                case "id": {
                    const el = document.getElementById(value);
                    return el ? [el] : [];
                }
                case "name":
                    return [...document.querySelectorAll(`[name="${CSS.escape(value)}"]`)];
                case "css":
                    return [...document.querySelectorAll(value)];
                case "xpath": {
                    const snap = document.evaluate(value, document, null, XPathResult.ORDERED_NODE_SNAPSHOT_TYPE, null);
                    return Array.from({ length: snap.snapshotLength }, (_, i) => snap.snapshotItem(i));
                }
            }
        } catch { }
        return [];
    };

    const count = (by, value) => findAll(by, value).length;

    const isVisible = (element) => {
        if (!element.checkVisibility({ contentVisibilityAuto: true, visibilityProperty: true, })) {
            return false;
        }

        const elementRectangle = element.getBoundingClientRect()
        if (elementRectangle.width === 0 || elementRectangle.height === 0) return false;

        return true;
    };

    const isClickable = (element) => {
        if (!isVisible(element)) return false;

        if (element.matches(':disabled') || element.closest('[aria-disabled="true"]')) return false;

        if (getComputedStyle(element).pointerEvents === 'none') return false;

        // something covering elements centre
        const r = element.getBoundingClientRect();
        const x = r.left + r.width / 2, y = r.top + r.height / 2;
        if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return true; // off-screen
        const root = element.getRootNode();
        const top = (root.elementFromPoint ? root : document).elementFromPoint(x, y);
        return !!top && (top === element || element.contains(top));
    };

    const exists = (by, value) => !!find(by, value);

    const click = (by, value) => {
        const element = find(by, value);
        if (!element) return false;
        element.scrollIntoView({ behavior: 'instant', block: 'center' });
        if (!isClickable(element)) return false;
        element.click();
        return true;
    };

    const hover = (by, value) => {
        const element = find(by, value);
        if (!element) return false;
        for (const target of [element.parentElement, element]) {
            if (!target) continue;
            target.dispatchEvent(new MouseEvent("mouseover", {bubbles: true, cancelable: true, view: window}));
            target.dispatchEvent(new MouseEvent("mouseenter", {bubbles: false, cancelable: true, view: window}));
            target.dispatchEvent(new MouseEvent("mousemove", {bubbles: true, cancelable: true, view: window}));

            target.dispatchEvent(new MouseEvent("mouseout", {bubbles: true, cancelable: true, view: window}));
            target.dispatchEvent(new MouseEvent("mouseleave", {bubbles: false, cancelable: true, view: window}));
        }
        return true
    }

    const setValue = (by, value, text) => {
        const element = find(by, value);
        if (!element) return false;
        element.focus();
        if (element.isContentEditable) {
            element.textContent = text;
        } else {
            const setter = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(element), 'value')?.set;
            if (!setter) return false;
            setter.call(element, text);
        }
        element.dispatchEvent(new Event("input", { bubbles: true }));
        element.dispatchEvent(new Event("change", { bubbles: true }));
        return true;
    };

    const pressEnter = (by, value) => {
        const element = find(by, value);
        if (!element) return false;
        element.focus();
        const init = { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true, cancelable: true };
        const down = element.dispatchEvent(new KeyboardEvent("keydown", init));
        const press = element.dispatchEvent(new KeyboardEvent("keypress", init));
        element.dispatchEvent(new KeyboardEvent("keyup", init));
        if (down && press && element instanceof HTMLInputElement && element.form) {
            element.form.requestSubmit();
        }
        return true;
    };

    const typeAndEnter = (by, value, text) => setValue(by, value, text) && pressEnter(by, value);

    const selectByValue = (by, value, optionValue) => {
        const element = find(by, value);
        if (!element) return false;
        if (!(element instanceof HTMLSelectElement)) return false;
        element.value = optionValue;
        if (element.value !== optionValue) return false;    // option doesn't exist
        element.dispatchEvent(new Event('input', { bubbles: true }));
        element.dispatchEvent(new Event('change', { bubbles: true }));
        return true;
    };

    const getText = (by, value) => {
        const element = find(by, value);
        if (!element) return null;

        if ("value" in element) { // eg. input, textarea, select
            return element.value;
        }

        return element.textContent;
    };

    const getImageSrc = (by, value) => {
        const element = find(by, value);
        if (!element) return null;

        if (element.tagName != "IMG") return null;

        return element.src;
    };

    const remove = (by, value) => {
        const element = find(by, value);
        if (!element) return null;
        
        element.remove()

        return true
    };

    const removeAll = (by, value) => {
        const elements = findAll(by, value);
        if (!elements) return null;
        
        elements.forEach(element => {
            element.remove()
        });

        return true
    };

    const results = {};
    const timers = {};

    const wait = (token, by, value, mode = 'presence', timeoutMs = 0, extra = null) => {
        const checks = {
            presence: element => !!element,
            visible: element => !!element && isVisible(element),
            clickable: element => !!element && isClickable(element),
            absent: element => !element,
            countAbove: () => findAll(by, value).length > extra,
            imageReady: element => !!element && element.tagName === 'IMG' && !!element.getAttribute('src'),
        };
        const check = checks[mode];
        if (!check) { results[token] = 'error: bad mode'; return; }
        const start = Date.now();

        const tick = () => {
            try {
                if (check(find(by, value))) {
                    clearInterval(timer);
                    results[token] = 'done';
                    return true;
                } else if (timeoutMs && Date.now() - start > timeoutMs) {
                    clearInterval(timer);
                    results[token] = 'timeout';
                    return true;
                }
            } catch (e) {
                clearInterval(timer)
                results[token] = `error: ${e.message}`
                return true;
            }
            return false;
        }

        results[token] = 'pending';
        clearInterval(timers[token]);
        const timer = setInterval(tick, 50);
        timers[token] = timer;
        tick();
    };

    const poll = (token) => { return results[token] ?? 'unknown' };

    const clear = (token) => {
        clearInterval(timers[token]);
        delete timers[token];
        delete results[token];
    };

    window.AutomatedWebPanel = { find, findAll, count, exists, click, hover, setValue, pressEnter, typeAndEnter, selectByValue, getText, getImageSrc, remove, removeAll, wait, poll, clear };
})();