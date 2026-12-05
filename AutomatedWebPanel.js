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
        if (element.checkVisibility({contentVisibilityAuto: true, visibilityProperty: true,}) == false) {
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

    window.AutomatedWebPanel = { find, };
})