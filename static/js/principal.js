document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-confirm]").forEach((element) => {
    element.addEventListener("click", (event) => {
      if (!window.confirm(element.dataset.confirm)) event.preventDefault();
    });
  });

  // Acordeón: cada módulo despliega sus tres tablas reales y su gestión de registros.
  document.querySelectorAll(".module-accordion-trigger").forEach((button) => {
    button.addEventListener("click", () => {
      const section = button.closest(".module-accordion");
      const submenu = section && section.querySelector(".module-submenu");
      if (!submenu) return;
      const willOpen = submenu.hidden;
      document.querySelectorAll(".module-accordion").forEach((item) => {
        item.classList.remove("is-open");
        const trigger = item.querySelector(".module-accordion-trigger");
        const panel = item.querySelector(".module-submenu");
        if (panel) panel.hidden = true;
        if (trigger) trigger.setAttribute("aria-expanded", "false");
      });
      if (willOpen) {
        submenu.hidden = false;
        section.classList.add("is-open");
        button.setAttribute("aria-expanded", "true");
      }
    });
  });

  // Menú lateral contraíble para ampliar el área de trabajo.
  const toggle = document.querySelector("[data-sidebar-toggle]");
  if (toggle) {
    toggle.addEventListener("click", () => {
      const collapsed = document.body.classList.toggle("sidebar-collapsed");
      toggle.setAttribute("aria-expanded", String(!collapsed));
      toggle.setAttribute("aria-label", collapsed ? "Mostrar menú" : "Ocultar menú");
    });
  }
});
