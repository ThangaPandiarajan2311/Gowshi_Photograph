import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Mail,
  Phone,
  MapPin,
  MessageCircle,
  Plus,
  CheckCircle2,
  Send,
} from "lucide-react";
import { InstagramIcon } from "../components/BrandIcons";
import { STUDIO_PROFILE } from "../data/studio";

/**
 * Contact & Booking Page adapted from 21st.dev "Contact Card" (component 5689)
 * Preserves its signature architectural crosshair-corner card layout in obsidian + champagne gold.
 */
export default function ContactPage() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
    service: STUDIO_PROFILE.services[0],
    eventDate: "",
    message: "",
  });
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  const infoItems = [
    { icon: Mail, label: "Email", value: STUDIO_PROFILE.contact.email },
    { icon: Phone, label: "Phone", value: STUDIO_PROFILE.contact.phone },
    { icon: MapPin, label: "Location", value: STUDIO_PROFILE.contact.location },
  ];

  return (
    <div className="min-h-screen bg-[#050505] pb-28 pt-32 text-white">
      <div className="mx-auto max-w-6xl px-6 sm:px-10">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="mb-14"
        >
          <p className="text-[11px] uppercase tracking-[0.28em] text-[#C8AD7E]">
            Reservations
          </p>
          <h1 className="mt-3 font-serif text-5xl font-light text-white sm:text-6xl">
            Contact &amp; Booking
          </h1>
        </motion.div>

        {/* Crosshair-Corner Contact Card (adapted from 21st.dev Contact Card #5689) */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.08 }}
          className="relative grid w-full border border-white/12 bg-[#09090B] lg:grid-cols-12"
        >
          <Plus className="pointer-events-none absolute -left-3 -top-3 h-6 w-6 text-[#C8AD7E]/70" strokeWidth={1.25} />
          <Plus className="pointer-events-none absolute -right-3 -top-3 h-6 w-6 text-[#C8AD7E]/70" strokeWidth={1.25} />
          <Plus className="pointer-events-none absolute -bottom-3 -left-3 h-6 w-6 text-[#C8AD7E]/70" strokeWidth={1.25} />
          <Plus className="pointer-events-none absolute -bottom-3 -right-3 h-6 w-6 text-[#C8AD7E]/70" strokeWidth={1.25} />

          {/* Left Column: Studio Info & Social Links */}
          <div className="flex flex-col justify-between p-8 sm:p-12 lg:col-span-5">
            <div>
              <h2 className="font-serif text-4xl font-light text-white">
                Begin a conversation
              </h2>
              <p className="mt-4 text-sm leading-relaxed text-[#A0A0A0]">
                Share your wedding date, location, and the photography coverage you envision. We respond personally to every booking inquiry.
              </p>

              <div className="mt-10 space-y-6">
                {infoItems.map(({ icon: Icon, label, value }) => (
                  <div key={label} className="flex items-start gap-4">
                    <div className="border border-white/12 bg-[#0E0E10] p-3 text-[#C8AD7E]">
                      <Icon className="h-4 w-4" />
                    </div>
                    <div>
                      <p className="text-[10px] uppercase tracking-[0.22em] text-[#A0A0A0]">
                        {label}
                      </p>
                      <p className="mt-1 text-sm text-white">{value}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-12 border-t border-white/10 pt-8">
              <p className="mb-4 text-[10px] uppercase tracking-[0.24em] text-[#666666]">
                Connect Directly
              </p>
              <div className="flex flex-wrap gap-3">
                <a
                  href={STUDIO_PROFILE.contact.instagramUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-2 rounded-full border border-white/15 px-5 py-2.5 text-[11px] uppercase tracking-[0.2em] text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
                >
                  <InstagramIcon className="h-3.5 w-3.5" />
                  <span>Instagram</span>
                </a>
                <a
                  href={STUDIO_PROFILE.contact.whatsappUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-2 rounded-full border border-white/15 px-5 py-2.5 text-[11px] uppercase tracking-[0.2em] text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
                >
                  <MessageCircle className="h-3.5 w-3.5" />
                  <span>WhatsApp</span>
                </a>
              </div>
            </div>
          </div>

          {/* Right Column: Booking Form */}
          <div className="border-t border-white/10 bg-[#0D0D0F] p-8 sm:p-12 lg:col-span-7 lg:border-l lg:border-t-0">
            {submitted ? (
              <div className="flex h-full min-h-[380px] flex-col items-center justify-center text-center">
                <CheckCircle2 className="h-12 w-12 text-[#C8AD7E]" strokeWidth={1.3} />
                <h3 className="mt-5 font-serif text-3xl text-white">
                  Inquiry Recorded
                </h3>
                <p className="mt-3 max-w-md text-sm leading-relaxed text-[#A0A0A0]">
                  Thank you, <span className="text-white">{form.name}</span>. Your {form.service.toLowerCase()} inquiry{form.eventDate ? ` for ${form.eventDate}` : ""} is ready. Connect this form to your email endpoint or send directly via WhatsApp.
                </p>
                <div className="mt-8 flex flex-wrap justify-center gap-3">
                  <button
                    type="button"
                    onClick={() => setSubmitted(false)}
                    className="rounded-full border border-white/20 px-6 py-2.5 text-[11px] uppercase tracking-[0.22em] text-white transition hover:border-[#C8AD7E] hover:text-[#C8AD7E]"
                  >
                    Send Another Note
                  </button>
                </div>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="grid gap-6 sm:grid-cols-2">
                  <label className="flex flex-col gap-2">
                    <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                      Name *
                    </span>
                    <input
                      required
                      type="text"
                      name="name"
                      value={form.name}
                      onChange={handleChange}
                      placeholder="Your full name"
                      className="border-b border-white/15 bg-transparent py-2.5 text-sm text-white placeholder-[#555555] transition focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                    />
                  </label>
                  <label className="flex flex-col gap-2">
                    <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                      Email *
                    </span>
                    <input
                      required
                      type="email"
                      name="email"
                      value={form.email}
                      onChange={handleChange}
                      placeholder="you@example.com"
                      className="border-b border-white/15 bg-transparent py-2.5 text-sm text-white placeholder-[#555555] transition focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                    />
                  </label>
                </div>

                <div className="grid gap-6 sm:grid-cols-2">
                  <label className="flex flex-col gap-2">
                    <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                      Phone *
                    </span>
                    <input
                      required
                      type="tel"
                      name="phone"
                      value={form.phone}
                      onChange={handleChange}
                      placeholder="+91 00000 00000"
                      className="border-b border-white/15 bg-transparent py-2.5 text-sm text-white placeholder-[#555555] transition focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                    />
                  </label>
                  <label className="flex flex-col gap-2">
                    <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                      Photography Service
                    </span>
                    <select
                      name="service"
                      value={form.service}
                      onChange={handleChange}
                      className="border-b border-white/15 bg-[#0D0D0F] py-2.5 text-sm text-white transition focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                    >
                      {STUDIO_PROFILE.services.map((svc) => (
                        <option key={svc} value={svc} className="bg-[#0D0D0F] text-white">
                          {svc}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>

                <label className="flex flex-col gap-2">
                  <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                    Event Date
                  </span>
                  <input
                    type="date"
                    name="eventDate"
                    value={form.eventDate}
                    onChange={handleChange}
                    className="border-b border-white/15 bg-transparent py-2.5 text-sm text-white transition [color-scheme:dark] focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                  />
                </label>

                <label className="flex flex-col gap-2">
                  <span className="text-[10px] uppercase tracking-[0.24em] text-[#A0A0A0]">
                    Message *
                  </span>
                  <textarea
                    required
                    rows={4}
                    name="message"
                    value={form.message}
                    onChange={handleChange}
                    placeholder="Tell us about the venue, schedule, and vision..."
                    className="resize-none border-b border-white/15 bg-transparent py-2.5 text-sm text-white placeholder-[#555555] transition focus:border-[#C8AD7E] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#C8AD7E]"
                  />
                </label>

                <button
                  type="submit"
                  className="mt-2 inline-flex w-full items-center justify-center gap-3 rounded-full bg-[#C8AD7E] px-8 py-4 text-[11px] font-medium uppercase tracking-[0.24em] text-[#050505] transition hover:bg-[#DFD0B4]"
                >
                  <Send className="h-3.5 w-3.5" />
                  <span>Send Booking Inquiry</span>
                </button>
              </form>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
