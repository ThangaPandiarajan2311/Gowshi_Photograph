import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { PHOTO_ARCHIVE, STUDIO_PROFILE } from "../data/studio";

export default function AboutPage() {
  const portrait = PHOTO_ARCHIVE[2]; // Gold & Kasavu portrait

  return (
    <div className="min-h-screen bg-[#050505] pb-28 pt-32 text-white">
      <div className="mx-auto max-w-7xl px-6 sm:px-10">
        {/* Heading */}
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="mb-16 border-b border-white/10 pb-10"
        >
          <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
            The Studio
          </p>
          <h1 className="mt-3 font-serif text-5xl font-light text-white sm:text-6xl">
            About
          </h1>
        </motion.div>

        {/* Portrait & Biography Split */}
        <div className="grid items-start gap-14 lg:grid-cols-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="lg:col-span-5"
          >
            <div
              className="overflow-hidden border border-white/10 bg-[#0B0B0C] p-2"
              style={{ aspectRatio: `${portrait.width} / ${portrait.height}` }}
            >
              <img
                src={portrait.src}
                alt="Signature portrait work"
                className="h-full w-full object-cover object-top"
              />
            </div>
            <p className="mt-3 text-[10px] uppercase tracking-[0.24em] text-[#666666]">
              From the archive — {portrait.title}
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.1 }}
            className="lg:col-span-7 lg:pl-8"
          >
            <h2 className="font-serif text-3xl font-light leading-snug text-white sm:text-4xl">
              {STUDIO_PROFILE.brandName}
            </h2>
            <p className="mt-2 text-xs uppercase tracking-[0.24em] text-[#C8AD7E]">
              {STUDIO_PROFILE.photographerName}
            </p>

            <div className="mt-8 space-y-6 text-base leading-relaxed text-[#A0A0A0]">
              {STUDIO_PROFILE.biography.map((para, i) => (
                <p key={i}>{para}</p>
              ))}
            </div>

            {STUDIO_PROFILE.isPlaceholderProfile && (
              <div className="mt-8 border border-[#C8AD7E]/25 bg-[#0C0B09] px-5 py-4 text-xs leading-relaxed text-[#A0A0A0]">
                Studio profile details, biography, photographer portrait, and verified achievements can be updated in{" "}
                <code className="text-[#C8AD7E]">src/data/studio.js</code>. No unverified awards or experience claims are displayed here.
              </div>
            )}

            {/* Photography Style Pillars */}
            <div className="mt-14 border-t border-white/10 pt-10">
              <p className="mb-8 text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
                Photography Style
              </p>
              <div className="grid gap-8 sm:grid-cols-3">
                {STUDIO_PROFILE.stylePillars.map((pillar) => (
                  <div key={pillar.index} className="border-t border-white/15 pt-4">
                    <span className="text-[11px] tracking-[0.24em] text-[#C8AD7E]">
                      {pillar.index}
                    </span>
                    <h3 className="mt-2 font-serif text-2xl text-white">
                      {pillar.title}
                    </h3>
                    <p className="mt-2 text-sm leading-relaxed text-[#A0A0A0]">
                      {pillar.detail}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-12 flex flex-wrap gap-4">
              <Link
                to="/portfolio"
                className="inline-flex items-center gap-3 rounded-full bg-[#C8AD7E] px-7 py-3 text-[11px] font-medium uppercase tracking-[0.24em] text-[#050505] transition hover:bg-[#DFD0B4]"
              >
                <span>View Portfolio</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
              <Link
                to="/contact"
                className="inline-flex items-center gap-3 rounded-full border border-white/20 px-7 py-3 text-[11px] uppercase tracking-[0.24em] text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
              >
                <span>Inquire for Dates</span>
              </Link>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
