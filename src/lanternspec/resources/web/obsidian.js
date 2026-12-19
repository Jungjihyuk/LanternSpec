// Stands in for the little of Obsidian that the Lantern plugins use, so a plain browser runs their own code.
// report/page.py puts this before one plugin in one HTML file. Nothing here knows what a plugin draws.
// A page is for looking only: what a plugin needs to change documents (Notice · TFile · the vault) is not here.
// Whatever else a plugin starts using from Obsidian has to be added here (tests/test_page.py names what is missing).
Object.assign(Element.prototype, {
  createEl(tag, options = {}) {
    const el = document.createElement(tag);
    if (options.cls) el.className = options.cls;
    if (options.text !== undefined) el.textContent = options.text;
    this.appendChild(el);
    return el;
  },
  createSpan(options) {
    return this.createEl("span", options);
  },
  appendText(text) {
    this.appendChild(document.createTextNode(text));
  },
  addClass(...names) {
    this.classList.add(...names);
  },
  empty() {
    this.replaceChildren();
  },
});

class MarkdownRenderChild {
  constructor(el) {
    this.containerEl = el;
  }

  // clean-up for when Obsidian takes the chart away; a page keeps its chart until it closes
  register() {}
}

class Modal {
  constructor(app) {
    this.app = app;
    this.modalEl = document.createElement("dialog");
    this.modalEl.className = "modal";
    this.contentEl = this.modalEl.createEl("div", { cls: "modal-content" });
  }

  open() {
    const close = this.modalEl.createEl("button", { cls: "modal-close", text: "×" });
    close.ariaLabel = "Close";
    close.addEventListener("click", () => this.close());
    // a click beside the window lands on the dialog itself; Escape closes a dialog by itself
    this.modalEl.addEventListener("click", (event) => event.target === this.modalEl && this.close());
    this.modalEl.addEventListener("close", () => {
      this.onClose();
      this.modalEl.remove();
    });
    document.body.appendChild(this.modalEl);
    this.onOpen();
    this.modalEl.showModal();
  }

  close() {
    this.modalEl.close();
  }
}

class Plugin {
  constructor(app) {
    this.app = app;
  }

  // a note has many code blocks; the page has one, already given as data
  registerMarkdownCodeBlockProcessor(name, draw) {
    draw(document.getElementById("data").textContent, document.getElementById("view"), { addChild: (child) => child.onload() });
  }
}

// an embedded browser may refuse storage: the choice is then kept only while the page is open
const app = {
  workspace: { openLinkText() {} }, // a page has no documents to open
  loadLocalStorage(key) {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  },
  saveLocalStorage(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, value);
    } catch {}
  },
};

function runPlugin(code) {
  const module = { exports: {} };
  code(module, () => ({ MarkdownRenderChild, Modal, Plugin }));
  new module.exports(app).onload();
}
