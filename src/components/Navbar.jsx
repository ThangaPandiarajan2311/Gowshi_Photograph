import React, { useState, useEffect } from "react";
import { NavLink, Link, useLocation } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Camera, Volume2, VolumeX, Menu, X } from "lucide-react";
import { STUDIO_PROFILE } from "../data/studio";
import { cameraAudio } from "../lib/audio";

const NAV_LINKS = [
  { to: "/", label: "Home" },
  { to: "/portfolio", label: "Portfolio" },
  { to: "/about", label: "About" },
  { to: "/contact", label: "Contact" },
];

export default function Navbar({ onReplayIntro }) {
  const [scrolled, setScrolled] = useState(false);
  const [soundOn, setSoundOn] = useState(cameraAudio.enabled);
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 36);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    setMenuOpen(false);
  }, [location.pathname]);

  const handleToggleSound = () => {
    setSoundOn(cameraAudio.toggle());
  };

  return (
    <header
      className={`fixed inset-x-0 top-0 z-30 transition-all duration-500 ${
        scrolled || menuOpen
          ? "border-b border-white/10 bg-[#050505]/88 backdrop-blur-xl"
          : "border-b border-transparent bg-gradient-to-b from-[#050505]/85 to-transparent"
      }`}
    >
      <div className="mx-auto flex h-20 max-w-7xl items-center justify-between px-6 sm:px-10">
        {/* Minimal Wordmark */}
        <Link to="/" className="group inline-flex items-baseline gap-3">
          <span className="font-serif text-2xl tracking-[0.04em] text-white transition group-hover:text-[#C8AD7E]">
            {STUDIO_PROFILE.brandName}
          </span>
        </Link>

        {/* Desktop Navigation */}
        <nav aria-label="Primary navigation" className="hidden items-center gap-9 md:flex">
          {NAV_LINKS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `relative py-1 text-[11px] uppercase tracking-[0.24em] transition-colors ${
                  isActive ? "text-white" : "text-[#A0A0A0] hover:text-white"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <span>{item.label}</span>
                  {isActive && (
                    <motion.span
                      layoutId="nav-gold-underline"
                      transition={{ type: "spring", stiffness: 380, damping: 32 }}
                      className="absolute inset-x-0 -bottom-0.5 h-px bg-[#C8AD7E]"
                    />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Subtle Utility Actions */}
        <div className="hidden items-center gap-3 md:flex">
          <button
            type="button"
            onClick={onReplayIntro}
            title="Replay 3D Camera Intro"
            aria-label="Replay 3D Camera Intro"
            className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/10 text-[#A0A0A0] transition hover:border-[#C8AD7E]/60 hover:text-[#C8AD7E]"
          >
            <Camera className="h-3.5 w-3.5" />
          </button>
          <button
            type="button"
            onClick={handleToggleSound}
            title={soundOn ? "Mute sound" : "Unmute sound"}
            aria-label={soundOn ? "Mute sound" : "Unmute sound"}
            className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/10 text-[#A0A0A0] transition hover:border-[#C8AD7E]/60 hover:text-[#C8AD7E]"
          >
            {soundOn ? <Volume2 className="h-3.5 w-3.5" /> : <VolumeX className="h-3.5 w-3.5" />}
          </button>
        </div>

        {/* Mobile Menu Trigger */}
        <button
          type="button"
          onClick={() => setMenuOpen((v) => !v)}
          aria-label={menuOpen ? "Close menu" : "Open menu"}
          className="inline-flex h-10 w-10 items-center justify-center text-white md:hidden"
        >
          {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {menuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
            className="overflow-hidden border-t border-white/10 bg-[#050505] md:hidden"
          >
            <div className="flex flex-col gap-5 px-6 py-8">
              {NAV_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  className={({ isActive }) =>
                    `font-serif text-3xl tracking-wide transition ${
                      isActive ? "text-[#C8AD7E]" : "text-white/85"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
              <div className="mt-2 flex items-center gap-4 border-t border-white/10 pt-5">
                <button
                  type="button"
                  onClick={onReplayIntro}
                  className="inline-flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-[#A0A0A0]"
                >
                  <Camera className="h-3.5 w-3.5 text-[#C8AD7E]" />
                  <span>Replay 3D Intro</span>
                </button>
                <button
                  type="button"
                  onClick={handleToggleSound}
                  className="inline-flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-[#A0A0A0]"
                >
                  {soundOn ? <Volume2 className="h-3.5 w-3.5 text-[#C8AD7E]" /> : <VolumeX className="h-3.5 w-3.5" />}
                  <span>{soundOn ? "Sound On" : "Muted"}</span>
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
