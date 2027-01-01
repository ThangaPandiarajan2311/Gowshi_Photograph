import React from "react";
import { Link } from "react-router-dom";
import { MessageCircle, Camera } from "lucide-react";
import { InstagramIcon } from "./BrandIcons";
import { STUDIO_PROFILE } from "../data/studio";

export default function Footer({ onReplayIntro }) {
  return (
    <footer className="border-t border-white/10 bg-[#050505] text-[#A0A0A0]">
      <div className="mx-auto flex max-w-7xl flex-col gap-10 px-6 py-16 sm:px-10 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="font-serif text-3xl text-white">{STUDIO_PROFILE.brandName}</p>
          <p className="mt-3 max-w-md text-sm leading-relaxed text-[#A0A0A0]">
            {STUDIO_PROFILE.tagline}
          </p>
          <button
            type="button"
            onClick={onReplayIntro}
            className="mt-6 inline-flex items-center gap-2 text-[11px] uppercase tracking-[0.24em] text-[#C8AD7E] transition hover:text-white"
          >
            <Camera className="h-3.5 w-3.5" />
            <span>Replay 3D Camera Experience</span>
          </button>
        </div>

        <div className="flex flex-col gap-6 md:items-end">
          <div className="flex flex-wrap gap-6 text-[11px] uppercase tracking-[0.22em]">
            <Link to="/" className="transition hover:text-white">Home</Link>
            <Link to="/portfolio" className="transition hover:text-white">Portfolio</Link>
            <Link to="/about" className="transition hover:text-white">About</Link>
            <Link to="/contact" className="transition hover:text-white">Contact</Link>
          </div>
          <div className="flex items-center gap-5">
            <a
              href={STUDIO_PROFILE.contact.instagramUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 text-xs text-white/80 transition hover:text-[#C8AD7E]"
            >
              <InstagramIcon className="h-4 w-4" />
              <span>Instagram</span>
            </a>
            <a
              href={STUDIO_PROFILE.contact.whatsappUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 text-xs text-white/80 transition hover:text-[#C8AD7E]"
            >
              <MessageCircle className="h-4 w-4" />
              <span>WhatsApp</span>
            </a>
          </div>
          <p className="text-[11px] tracking-[0.16em] text-[#666666]">
            © {new Date().getFullYear()} {STUDIO_PROFILE.brandName}. All photographs preserved as uploaded.
          </p>
        </div>
      </div>
    </footer>
  );
}
