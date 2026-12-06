(() => {
    if (window.AutomatedWebPanel) return;

    const find = (by, value) => {
        switch (by) {
            case "id":
                return document.getElementById(value)
            case "name":
                return document.querySelector(`[name="${CSS.escape(value)}"]`);
            case "css":
                return document.querySelector(value);
            case "xpath":
                return document.evaluate(value, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
            default:
                throw new Error(`Unknown locator: ${by}`)
        }
    }

    const isVisible = (element) => {
        if (element.checkVisibility({ contentVisibilityAuto: true, visibilityProperty: true, }) == false) {
            return false;
        }

        const elementRectangle = element.getBoundingClientRect()
        if (elementRectangle.width === 0 || elementRectangle.height === 0) return false;

        return true;
    }

    const isClickable = (element) => {
        if (!isVisible(element)) return false;

        if (element.disabled || element.matches(':disabled')) return false;

        return true;
    }

    const click = (by, value) => {
        const element = find(by, value);
        if (!element) return false;
        element.scrollIntoView({ behavior: 'instant', block: 'center' });
        element.click();
        return true;
    }

    const setValue = (by, value, text) => {
        const element = find(by, value);
        if (!element) return false;
        element.focus();
        // native setter so react/vue listeners notice the change
        const proto = el instanceof HTMLTextAreaElement
            ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
        Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, text);
        element.dispatchEvent(new Event("input", { bubbles: true }));
        element.dispatchEvent(new Event("change", { bubbles: true }));
        return true;
    }

    const selectByValue = (by, value, optionValue) => {
        const element = find(by, value);
        if (!element) return false;
        element.value = optionValue;
        element.dispatchEvent(new Event('change', { bubbles: true }));
        return element.value === optionValue;
    }

    const getText = (by, value) => {
        const element = find(by, value);
        return element ? element.innerText : null;
    }


    const results = {};

    const wait = (token, by, value, mode = 'presence', timeoutMs = 0) => {
        const checks = {
            presence: element => !!element,
            visible: element => !!element && isVisible(element),
            clickable: element => !!element && isClickable(element),
            absent: element => !element,
        };
        const check = checks[mode];
        if (!check) { results[token] = 'error: bad mode'; return; }
        const start = Date.now();
        results[token] = 'pending'
        const timer = setInterval(() => {
            try {
                if (check(find(by, value))) {
                    clearInterval(timer);
                    results[token] = 'done';
                } else if (timeoutMs && Date.now() - start > timeoutMs) {
                    clearInterval(timer);
                    results[token] = 'timeout';
                }
            } catch (e) {
                clearInterval(timer)
                results[token] = `error: ${e.message}`
            }
        }, 50);
    };

    const poll = (token) => { return results[token] ?? 'unknown' };

    const clear = (token) => { delete results[token] };

    window.AutomatedWebPanel = {find, click, setValue, selectByValue, getText, wait, poll, clear};
})