import { useState } from "react";

function Header() {
  const [open, setOpen] = useState(false);

  const links = [
    { label: "Home", href: "#home" },
    { label: "Features", href: "#features" },
    { label: "Contact", href: "#contact" },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white/90 shadow-md backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between p-4 md:p-6">
        <a href="#home" className="text-xl font-bold text-indigo-600">
          <i className="fa-solid fa-bolt mr-2" />
          Nova
        </a>

        <button
          className="text-2xl text-gray-700 md:hidden"
          onClick={() => setOpen(!open)}
          aria-label="Toggle menu"
        >
          <i className={open ? "fa-solid fa-xmark" : "fa-solid fa-bars"} />
        </button>

        <ul className="hidden items-center gap-6 md:flex">
          {links.map((link) => (
            <li key={link.label}>
              <a
                href={link.href}
                className="font-medium text-gray-700 transition hover:text-indigo-600"
              >
                {link.label}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      {open && (
        <ul className="flex flex-col gap-4 border-t bg-white px-6 pb-6 pt-4 md:hidden">
          {links.map((link) => (
            <li key={link.label}>
              <a
                href={link.href}
                className="font-medium text-gray-700"
                onClick={() => setOpen(false)}
              >
                {link.label}
              </a>
            </li>
          ))}
        </ul>
      )}
    </header>
  );
}

export default Header;
