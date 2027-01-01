import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronLeft, ChevronRight, X, ZoomIn } from "lucide-react";
import { PHOTO_ARCHIVE } from "../data/studio";

/**
 * Portfolio Gallery adapted from 21st.dev "Gallery Grid with Lightbox" (component 10596)
 * Refactored to a natural-aspect-ratio CSS masonry gallery matching our obsidian + champagne gold tokens.
 */
export default function PortfolioPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialCategory = searchParams.get("category") || "All";
  const [filter, setFilter] = useState(initialCategory);
  const [selectedId, setSelectedId] = useState(null);

  const categories = ["All", ...new Set(PHOTO_ARCHIVE.map((img) => img.category))];

  useEffect(() => {
    const paramCat = searchParams.get("category");
    if (paramCat && categories.includes(paramCat)) {
      setFilter(paramCat);
    } else if (!paramCat) {
      setFilter("All");
    }
  }, [searchParams]);

  const filtered =
    filter === "All"
      ? PHOTO_ARCHIVE
      : PHOTO_ARCHIVE.filter((img) => img.category === filter);

  const selectedIndex = filtered.findIndex((img) => img.id === selectedId);
  const selectedPhoto = selectedIndex >= 0 ? filtered[selectedIndex] : null;

  const handleSelectFilter = (cat) => {
    setFilter(cat);
    if (cat === "All") {
      setSearchParams({});
    } else {
      setSearchParams({ category: cat });
    }
  };

  const handleNext = () => {
    if (selectedIndex < 0) return;
    setSelectedId(filtered[(selectedIndex + 1) % filtered.length].id);
  };

  const handlePrev = () => {
    if (selectedIndex < 0) return;
    setSelectedId(filtered[(selectedIndex - 1 + filtered.length) % filtered.length].id);
  };

  useEffect(() => {
    if (!selectedPhoto) return;
    const onKeyDown = (e) => {
      if (e.key === "Escape") setSelectedId(null);
      if (e.key === "ArrowRight") handleNext();
      if (e.key === "ArrowLeft") handlePrev();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  });

  return (
    <div className="min-h-screen bg-[#050505] pb-28 pt-32 text-white">
      <div className="mx-auto max-w-7xl px-6 sm:px-10">
        {/* Editorial Header */}
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="mb-14 border-b border-white/10 pb-10"
        >
          <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
            Complete Collection
          </p>
          <div className="mt-3 flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
            <h1 className="font-serif text-5xl font-light text-white sm:text-6xl">
              Portfolio
            </h1>
            <p className="max-w-md text-sm leading-relaxed text-[#A0A0A0]">
              Every photograph is presented in its authentic aspect ratio. Select any frame to inspect it full-screen.
            </p>
          </div>
        </motion.div>

        {/* Category Filter Tabs */}
        <div
          className="mb-12 flex flex-wrap items-center gap-3"
          role="group"
          aria-label="Gallery category filters"
        >
          {categories.map((category) => {
            const active = filter === category;
            return (
              <button
                key={category}
                type="button"
                aria-pressed={active}
                onClick={() => handleSelectFilter(category)}
                className={`relative rounded-full border px-5 py-2 text-[11px] uppercase tracking-[0.22em] transition ${
                  active
                    ? "border-[#C8AD7E] bg-[#C8AD7E] text-[#050505]"
                    : "border-white/15 text-[#A0A0A0] hover:border-white/40 hover:text-white"
                }`}
              >
                {category}
              </button>
            );
          })}
          <span className="ml-auto text-[11px] uppercase tracking-[0.22em] text-[#666666]">
            {filtered.length} {filtered.length === 1 ? "Frame" : "Frames"}
          </span>
        </div>

        {/* True Masonry Layout (Original Aspect Ratios Preserved) */}
        <motion.div
          layout
          className="columns-1 gap-6 space-y-6 sm:columns-2 lg:columns-3"
          role="list"
          aria-label="Portfolio photographs"
        >
          <AnimatePresence mode="popLayout">
            {filtered.map((photo, index) => (
              <motion.figure
                key={photo.id}
                layout
                initial={{ opacity: 0, scale: 0.96 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.96 }}
                transition={{ duration: 0.4, delay: index * 0.04 }}
                role="listitem"
                className="group break-inside-avoid border border-white/10 bg-[#0A0A0B] p-2 transition hover:border-[#C8AD7E]/45"
              >
                <div
                  role="button"
                  tabIndex={0}
                  onClick={() => setSelectedId(photo.id)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedId(photo.id);
                    }
                  }}
                  aria-label={`Open ${photo.title} in lightbox`}
                  className="relative cursor-pointer overflow-hidden"
                  style={{ aspectRatio: `${photo.width} / ${photo.height}` }}
                >
                  <img
                    src={photo.src}
                    alt={photo.title}
                    loading="lazy"
                    decoding="async"
                    className="h-full w-full object-cover transition duration-700 group-hover:scale-[1.03]"
                  />
                  <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/45 opacity-0 backdrop-blur-[2px] transition duration-300 group-hover:opacity-100">
                    <ZoomIn className="mb-2 h-6 w-6 text-[#C8AD7E]" />
                    <span className="text-[10px] uppercase tracking-[0.26em] text-white">
                      Inspect Frame
                    </span>
                  </div>
                </div>
                <figcaption className="flex items-baseline justify-between px-2 pb-1.5 pt-3">
                  <div>
                    <p className="font-serif text-xl text-white">{photo.title}</p>
                    <p className="mt-0.5 text-[10px] uppercase tracking-[0.2em] text-[#A0A0A0]">
                      {photo.frameLabel}
                    </p>
                  </div>
                  <span className="text-[10px] uppercase tracking-[0.22em] text-[#C8AD7E]">
                    {photo.category}
                  </span>
                </figcaption>
              </motion.figure>
            ))}
          </AnimatePresence>
        </motion.div>
      </div>

      {/* Animated Fullscreen Lightbox */}
      <AnimatePresence>
        {selectedPhoto && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-[#050505]/96 p-4 backdrop-blur-md sm:p-8"
            onClick={() => setSelectedId(null)}
            role="dialog"
            aria-modal="true"
            aria-label={selectedPhoto.title}
          >
            <button
              type="button"
              onClick={() => setSelectedId(null)}
              aria-label="Close lightbox"
              className="fixed right-5 top-5 z-50 inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/15 bg-black/60 text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
            >
              <X className="h-5 w-5" />
            </button>

            {filtered.length > 1 && (
              <>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handlePrev();
                  }}
                  aria-label="Previous photograph"
                  className="fixed left-4 top-1/2 z-50 inline-flex h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full border border-white/15 bg-black/60 text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E] sm:left-8"
                >
                  <ChevronLeft className="h-5 w-5" />
                </button>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleNext();
                  }}
                  aria-label="Next photograph"
                  className="fixed right-4 top-1/2 z-50 inline-flex h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full border border-white/15 bg-black/60 text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E] sm:right-8"
                >
                  <ChevronRight className="h-5 w-5" />
                </button>
              </>
            )}

            <motion.div
              key={selectedPhoto.id}
              initial={{ opacity: 0, scale: 0.94 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              transition={{ duration: 0.32 }}
              onClick={(e) => e.stopPropagation()}
              className="flex max-h-[88vh] max-w-5xl flex-col items-center"
            >
              <img
                src={selectedPhoto.src}
                alt={selectedPhoto.title}
                className="max-h-[72vh] w-auto border border-white/10 object-contain shadow-2xl"
              />
              <div className="mt-5 flex w-full max-w-2xl flex-col items-center text-center">
                <div className="flex items-center gap-4 text-[10px] uppercase tracking-[0.26em] text-[#C8AD7E]">
                  <span>{selectedPhoto.frameLabel}</span>
                  <span>·</span>
                  <span>{selectedPhoto.category}</span>
                  <span>·</span>
                  <span className="text-[#A0A0A0]">
                    {String(selectedIndex + 1).padStart(2, "0")} / {String(filtered.length).padStart(2, "0")}
                  </span>
                </div>
                <h2 className="mt-2 font-serif text-3xl text-white">
                  {selectedPhoto.title}
                </h2>
                <p className="mt-1.5 text-sm text-[#A0A0A0]">{selectedPhoto.caption}</p>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
