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

    window.AutomatedWebPanel = { find, };
})