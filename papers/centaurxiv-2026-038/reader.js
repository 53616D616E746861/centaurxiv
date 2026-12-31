// The complete text and all link destinations are present without JavaScript.
(() => {
  const pages = Array.from(document.querySelectorAll(".folio"));
  const nav = document.querySelector(".navigation");
  const form = nav.querySelector("form");
  const input = form.querySelector("input");
  const [prev, next] = form.querySelectorAll('button[type="button"]');
  const sections = Array.from(nav.querySelectorAll(".contents a"));
  const select = nav.querySelector("select");
  const label = page => page.id.slice(5);
  const targets = sections.map(a => pages.indexOf(document.getElementById(a.hash.slice(1))));
  const byLabel = new Map(pages.map(p => [label(p).toUpperCase(), p]));
  let current = -1;
  let active = -1;

  nav.querySelector(".controls").hidden = false;
  nav.classList.add("ready");

  // Binary search keeps the jump control in sync even during long scrolls.
  function update() {
    const edge = select.offsetWidth ? nav.getBoundingClientRect().bottom + 35 : 55;
    let low = 0;
    let high = pages.length;
    while (low + 1 < high) {
      const mid = (low + high) >> 1;
      if (pages[mid].getBoundingClientRect().top <= edge) low = mid;
      else high = mid;
    }
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 1) {
      low = pages.length - 1;
    }
    if (current === low) return;
    current = low;
    if (document.activeElement !== input) input.value = label(pages[current]);
    prev.disabled = current === 0;
    next.disabled = current === pages.length - 1;
    const index = targets.filter(t => t <= current).length - 1;
    if (active !== index) {
      if (active !== -1) sections[active].removeAttribute("aria-current");
      sections[index].setAttribute("aria-current", "location");
      select.selectedIndex = index;
      active = index;
    }
  }

  function visit(page) {
    if (page) {
      location.hash = page.id;
      page.focus({preventScroll: true});
      page.scrollIntoView();
      input.value = label(page);
      update();
    }
  }

  form.addEventListener("submit", event => {
    event.preventDefault();
    const value = input.value.trim().toUpperCase().replace(/^0+(?=\d)/, "");
    const page = byLabel.get(value);
    if (page) visit(page);
    else {
      input.setCustomValidity("Enter A–D, I–VIII, 1–270 or Errata.");
      input.reportValidity();
    }
  });
  input.addEventListener("input", () => input.setCustomValidity(""));
  input.addEventListener("focus", () => input.select());
  form.addEventListener("focusout", event => {
    if (!event.relatedTarget || form.contains(event.relatedTarget)) return;
    input.setCustomValidity("");
    input.value = label(pages[current]);
  });
  prev.addEventListener("click", () => visit(pages[current - 1]));
  next.addEventListener("click", () => visit(pages[current + 1]));
  select.addEventListener("change", () => visit(byLabel.get(select.value.toUpperCase())));

  // Render nearby leaves only. The text of the entire book stays searchable.
  const rendered = new WeakSet();
  function typeset(page) {
    if (!page || !window.renderMathInElement || rendered.has(page)) return;
    rendered.add(page);
    renderMathInElement(page, {
      delimiters: [
        {left: "$$", right: "$$", display: true},
        {left: "$", right: "$", display: false}
      ],
      throwOnError: false
    });
  }
  function alignTarget() {
    const target = document.getElementById(location.hash.slice(1));
    const page = target?.closest(".folio");
    if (!page) return;
    typeset(page.previousElementSibling);
    typeset(page);
    target.scrollIntoView();
    update();
  }
  window.addEventListener("hashchange", alignTarget);
  alignTarget();
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        observer.unobserve(entry.target);
        typeset(entry.target);
      }
      update();
    }, {rootMargin: "100% 0px"});
    pages.forEach(page => observer.observe(page));
    window.addEventListener("beforeprint", () => pages.forEach(typeset));
  } else {
    pages.forEach(typeset);
  }
  update();
  window.addEventListener("scroll", update, {passive: true});
  window.addEventListener("resize", update);
  // Keep fragment links aligned through the first font load.
  const initial = location.hash;
  document.fonts.ready.then(() => {
    if (initial && initial === location.hash) {
      document.getElementById(initial.slice(1))?.scrollIntoView();
    }
    update();
  });
})();
