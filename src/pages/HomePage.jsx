import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ArrowRight, ArrowUpRight, MessageCircle } from "lucide-react";
import { InstagramIcon } from "../components/BrandIcons";
import { PHOTO_ARCHIVE, CATEGORIES, STUDIO_PROFILE } from "../data/studio";

const easeEditorial = [0.22, 1, 0.36, 1];

export default function HomePage() {
  const featuredPhotos = PHOTO_ARCHIVE.filter((p) => p.featured).slice(0, 6);
  const heroPhoto = PHOTO_ARCHIVE[6]; // Shower of Petals
  const aboutPortrait = PHOTO_ARCHIVE[0]; // Quiet Poise

  return (
    <div className="bg-[#050505] text-white">
      {/* A. HERO SECTION */}
      <section className="relative flex min-h-screen items-end overflow-hidden pb-20 pt-32 sm:pb-28">
        <img
          src={heroPhoto.src}
          alt={heroPhoto.title}
          className="absolute inset-0 h-full w-full object-cover object-[center_22%] opacity-60"
        />
        <div
          className="pointer-events-none absolute inset-0"
          style={{
            background:
              "linear-gradient(180deg, rgba(5,5,5,0.68) 0%, rgba(5,5,5,0.28) 42%, rgba(5,5,5,0.92) 86%, #050505 100%)",
          }}
        />
        <div
          className="pointer-events-none absolute inset-0"
          style={{
            background:
              "linear-gradient(90deg, rgba(5,5,5,0.82) 0%, rgba(5,5,5,0.34) 55%, rgba(5,5,5,0.18) 100%)",
          }}
        />

        <div className="relative z-10 mx-auto w-full max-w-7xl px-6 sm:px-10">
          <motion.div
            initial={{ opacity: 0, y: 26 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.9, ease: easeEditorial }}
            className="max-w-3xl"
          >
            <div className="mb-6 flex items-center gap-4">
              <span className="h-px w-10 bg-[#C8AD7E]" />
              <span className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
                Editorial &amp; Wedding Photography
              </span>
            </div>

            <h1 className="font-serif text-5xl font-light leading-[1.02] tracking-[-0.01em] text-white sm:text-7xl lg:text-8xl">
              {STUDIO_PROFILE.brandName}
            </h1>

            <p className="mt-6 max-w-xl text-base leading-relaxed text-white/80 sm:text-lg">
              {STUDIO_PROFILE.tagline}
            </p>

            <div className="mt-10 flex flex-wrap items-center gap-6">
              <Link
                to="/portfolio"
                className="group inline-flex items-center gap-3 rounded-full border border-[#C8AD7E]/70 bg-[#C8AD7E] px-7 py-3.5 text-[11px] font-medium uppercase tracking-[0.24em] text-[#050505] transition duration-300 hover:bg-[#DFD0B4]"
              >
                <span>Explore Portfolio</span>
                <ArrowRight className="h-3.5 w-3.5 transition-transform duration-300 group-hover:translate-x-1" />
              </Link>
              <Link
                to="/contact"
                className="editorial-link text-[11px] uppercase tracking-[0.24em] text-white/85 transition hover:text-white"
              >
                <span>Book a Session</span>
                <ArrowUpRight className="h-3.5 w-3.5 text-[#C8AD7E]" />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* B. FEATURED WORK (Asymmetric Editorial Showcase — Preserves Natural Aspect Ratios) */}
      <section className="mx-auto max-w-7xl px-6 py-24 sm:px-10 sm:py-32">
        <div className="mb-16 flex flex-col gap-6 border-b border-white/10 pb-8 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
              Selected Archive
            </p>
            <h2 className="mt-3 font-serif text-4xl font-light text-white sm:text-5xl">
              Featured Work
            </h2>
          </div>
          <Link
            to="/portfolio"
            className="editorial-link self-start text-[11px] uppercase tracking-[0.24em] text-[#A0A0A0] transition hover:text-white md:self-auto"
          >
            <span>View All {PHOTO_ARCHIVE.length} Frames</span>
            <ArrowRight className="h-3.5 w-3.5 text-[#C8AD7E]" />
          </Link>
        </div>

        <div className="columns-1 gap-8 space-y-8 sm:columns-2 lg:columns-3">
          {featuredPhotos.map((photo, index) => (
            <motion.article
              key={photo.id}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.18 }}
              transition={{ duration: 0.75, delay: index * 0.06, ease: easeEditorial }}
              className="group break-inside-avoid"
            >
              <Link to={`/portfolio?category=${encodeURIComponent(photo.category)}`} className="block">
                <div
                  className="relative overflow-hidden bg-[#0E0E10]"
                  style={{ aspectRatio: `${photo.width} / ${photo.height}` }}
                >
                  <img
                    src={photo.src}
                    alt={photo.title}
                    loading="lazy"
                    decoding="async"
                    className="h-full w-full object-cover transition duration-700 ease-out group-hover:scale-[1.03]"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent opacity-0 transition-opacity duration-500 group-hover:opacity-100" />
                  <div className="absolute inset-x-0 bottom-0 flex items-center justify-between p-5 opacity-0 transition-all duration-500 group-hover:translate-y-0 group-hover:opacity-100">
                    <span className="text-[10px] uppercase tracking-[0.24em] text-[#C8AD7E]">
                      {photo.frameLabel}
                    </span>
                    <ArrowUpRight className="h-4 w-4 text-white" />
                  </div>
                </div>
                <div className="mt-4 flex items-baseline justify-between gap-4 border-b border-white/10 pb-3">
                  <h3 className="font-serif text-2xl text-white transition group-hover:text-[#C8AD7E]">
                    {photo.title}
                  </h3>
                  <span className="text-[10px] uppercase tracking-[0.22em] text-[#A0A0A0]">
                    {photo.category}
                  </span>
                </div>
              </Link>
            </motion.article>
          ))}
        </div>
      </section>

      {/* C. ABOUT PREVIEW */}
      <section className="border-y border-white/10 bg-[#080809]">
        <div className="mx-auto grid max-w-7xl items-center gap-14 px-6 py-24 sm:px-10 sm:py-32 lg:grid-cols-12">
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.85, ease: easeEditorial }}
            className="lg:col-span-5"
          >
            <div
              className="relative overflow-hidden border border-white/10 bg-[#101012]"
              style={{ aspectRatio: `${aboutPortrait.width} / ${aboutPortrait.height}` }}
            >
              <img
                src={aboutPortrait.src}
                alt="Editorial portrait work"
                loading="lazy"
                className="h-full w-full object-cover object-top"
              />
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.85, delay: 0.1, ease: easeEditorial }}
            className="lg:col-span-7 lg:pl-8"
          >
            <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
              The Philosophy
            </p>
            <h2 className="mt-4 font-serif text-4xl font-light leading-[1.15] text-white sm:text-5xl">
              Restraint, presence, and photographs built to endure.
            </h2>
            <p className="mt-6 max-w-xl text-base leading-relaxed text-[#A0A0A0]">
              {STUDIO_PROFILE.shortIntro}
            </p>
            <div className="mt-10">
              <Link
                to="/about"
                className="group inline-flex items-center gap-3 rounded-full border border-white/20 px-7 py-3 text-[11px] uppercase tracking-[0.24em] text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
              >
                <span>Discover More</span>
                <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* D. PHOTOGRAPHY CATEGORIES */}
      <section className="mx-auto max-w-7xl px-6 py-24 sm:px-10 sm:py-32">
        <div className="mb-14">
          <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
            Commissions
          </p>
          <h2 className="mt-3 font-serif text-4xl font-light text-white sm:text-5xl">
            Photography Categories
          </h2>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {CATEGORIES.map((cat, idx) => (
            <motion.div
              key={cat.name}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.65, delay: idx * 0.06, ease: easeEditorial }}
            >
              <Link
                to={`/portfolio?category=${encodeURIComponent(cat.name)}`}
                className="group relative block overflow-hidden border border-white/10 bg-[#0B0B0C]"
              >
                <div className="aspect-[3/4] overflow-hidden">
                  <img
                    src={cat.cover}
                    alt={cat.name}
                    loading="lazy"
                    className="h-full w-full object-cover object-top transition duration-700 group-hover:scale-105"
                  />
                </div>
                <div
                  className="absolute inset-0"
                  style={{
                    background:
                      "linear-gradient(180deg, rgba(5,5,5,0.05) 35%, rgba(5,5,5,0.88) 100%)",
                  }}
                />
                <div className="absolute inset-x-0 bottom-0 p-6">
                  <div className="flex items-center justify-between">
                    <h3 className="font-serif text-3xl text-white transition group-hover:text-[#C8AD7E]">
                      {cat.name}
                    </h3>
                    <ArrowUpRight className="h-4 w-4 text-[#C8AD7E] opacity-75 transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
                  </div>
                  <p className="mt-1.5 text-xs text-[#A0A0A0]">{cat.subtitle}</p>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      </section>

      {/* E. CONTACT CALL TO ACTION */}
      <section className="border-t border-white/10 bg-[#070708]">
        <div className="mx-auto max-w-4xl px-6 py-28 text-center sm:px-10 sm:py-36">
          <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
            Inquiries &amp; Bookings
          </p>
          <h2 className="mt-5 font-serif text-4xl font-light leading-tight text-white sm:text-6xl">
            Tell us about your day, light, and story.
          </h2>
          <p className="mx-auto mt-6 max-w-lg text-sm leading-relaxed text-[#A0A0A0] sm:text-base">
            Available for weddings, intimate portraits, and cultural celebrations. Reach out to reserve your date.
          </p>

          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/contact"
              className="inline-flex items-center gap-3 rounded-full bg-[#C8AD7E] px-8 py-3.5 text-[11px] font-medium uppercase tracking-[0.24em] text-[#050505] transition hover:bg-[#DFD0B4]"
            >
              <span>Reserve a Date</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
            <a
              href={STUDIO_PROFILE.contact.instagramUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 rounded-full border border-white/15 px-6 py-3.5 text-[11px] uppercase tracking-[0.22em] text-white/85 transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
            >
              <InstagramIcon className="h-3.5 w-3.5" />
              <span>Instagram</span>
            </a>
            <a
              href={STUDIO_PROFILE.contact.whatsappUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 rounded-full border border-white/15 px-6 py-3.5 text-[11px] uppercase tracking-[0.22em] text-white/85 transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
            >
              <MessageCircle className="h-3.5 w-3.5" />
              <span>WhatsApp</span>
            </a>
          </div>
        </div>
      </section>
    </div>
  );
}
