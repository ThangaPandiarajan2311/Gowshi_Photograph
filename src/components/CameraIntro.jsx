import React, { useCallback, useEffect, useMemo, useRef, useState, Suspense } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Environment, Lightformer, useGLTF, ContactShadows } from "@react-three/drei";
import * as THREE from "three";
import gsap from "gsap";
import { Volume2, VolumeX, ArrowRight } from "lucide-react";
import { PHOTO_ARCHIVE, STUDIO_PROFILE } from "../data/studio";
import { cameraAudio } from "../lib/audio";

const GLB_URL = "/models/dslr_camera.glb";

/** Subtle atmospheric studio dust motes floating inside the darkroom light cones */
function StudioParticles({ count = 90 }) {
  const pointsRef = useRef(null);
  const positions = useMemo(() => {
    const arr = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      arr[i * 3] = (Math.random() - 0.5) * 9.5;
      arr[i * 3 + 1] = (Math.random() - 0.5) * 5.5;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 6.0 - 0.6;
    }
    return arr;
  }, [count]);

  useFrame((state, delta) => {
    if (!pointsRef.current) return;
    pointsRef.current.rotation.y += delta * 0.018;
    pointsRef.current.position.y = Math.sin(state.clock.elapsedTime * 0.25) * 0.08;
  });

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        color="#d8c39b"
        size={0.022}
        transparent
        opacity={0.32}
        depthWrite={false}
        sizeAttenuation
      />
    </points>
  );
}

/** Real Blender 5.3 DSLR GLB Model with interactive shutter button & flash burst */
function DSLRCameraModel({ phase, onCapture, flashLightRef, reducedMotion }) {
  const groupRef = useRef(null);
  const { scene } = useGLTF(GLB_URL);
  const pointerTarget = useRef({ x: 0, y: 0 });
  const shutterBaseY = useRef(null);
  const shutterRef = useRef(null);
  const flashCoreRef = useRef(null);
  const flashMatRef = useRef(null);
  const animState = useRef({
    revealProgress: 0,
    rotY: -0.62,
    rotX: 0.12,
    camZ: -0.65,
    shutterPress: 0,
    flashIntensity: 0,
    recoilZ: 0,
    paused: false,
  });

  // Locate key Blender-named nodes for direct, glitch-free GSAP animation
  const clonedScene = useMemo(() => {
    const clone = scene.clone(true);
    clone.traverse((child) => {
      if (!child.isMesh) return;
      child.castShadow = true;
      child.receiveShadow = true;

      if (child.name === "Shutter_Button" || child.name.includes("Shutter_Button")) {
        // Only capture main shutter button, not ring
        if (child.name === "Shutter_Button") {
          shutterRef.current = child;
          shutterBaseY.current = child.position.y;
        }
      }
      if (child.name === "Lens_Flash_Emitter") {
        flashCoreRef.current = child;
        child.scale.set(0.001, 0.001, 0.001);
        if (child.material) {
          const mat = child.material.clone();
          mat.emissive = new THREE.Color("#fff9ee");
          mat.emissiveIntensity = 0;
          child.material = mat;
          flashMatRef.current = mat;
        }
      }
      // Enhance optical front lens glass crispness in Three.js WebGL PBR
      if (child.name === "Lens_Glass_Front" && child.material) {
        child.material = new THREE.MeshPhysicalMaterial({
          color: new THREE.Color("#0d221c"),
          metalness: 0.08,
          roughness: 0.04,
          transmission: 0.85,
          ior: 1.62,
          thickness: 0.25,
          reflectivity: 1.0,
          clearcoat: 1.0,
          clearcoatRoughness: 0.02,
          attenuationColor: new THREE.Color("#36b584"),
          attenuationDistance: 1.2,
          transparent: true,
          opacity: 0.72,
        });
      }
      if (child.name === "Lens_Glass_Inner" && child.material) {
        child.material = new THREE.MeshPhysicalMaterial({
          color: new THREE.Color("#2a1642"),
          metalness: 0.18,
          roughness: 0.06,
          transmission: 0.55,
          ior: 1.54,
          clearcoat: 1.0,
          clearcoatRoughness: 0.03,
          transparent: true,
          opacity: 0.82,
        });
      }
    });
    return clone;
  }, [scene]);

  // GSAP-orchestrated entry & cinematic lens rotation timeline
  useEffect(() => {
    const s = animState.current;
    if (reducedMotion) {
      s.revealProgress = 1;
      s.rotY = -0.18;
      s.rotX = 0.05;
      s.camZ = 0.0;
      return;
    }
    const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
    tl.to(s, {
      revealProgress: 1,
      camZ: 0.0,
      rotY: -0.24,
      rotX: 0.06,
      duration: 2.2,
    }).to(s, {
      rotY: 0.12,
      rotX: 0.02,
      duration: 2.6,
      ease: "sine.inOut",
    });
    return () => tl.kill();
  }, [reducedMotion]);

  // Trigger physical shutter press + recoil + lens flash burst when phase changes to 'capturing'
  useEffect(() => {
    if (phase !== "capturing") return;
    const s = animState.current;
    s.paused = true;

    const tl = gsap.timeline();
    // Snap lens forward toward viewer briefly as shutter trips
    tl.to(s, { rotY: 0.0, rotX: 0.015, duration: 0.22, ease: "power2.out" }, 0);
    // Physical shutter button down & spring return
    tl.to(s, { shutterPress: 1, duration: 0.08, ease: "power3.in" }, 0.04)
      .to(s, { recoilZ: -0.11, duration: 0.06, ease: "power3.out" }, 0.09)
      .to(s, { flashIntensity: 1, duration: 0.05, ease: "power4.out" }, 0.10)
      .to(s, { shutterPress: 0, duration: 0.24, ease: "elastic.out(1, 0.55)" }, 0.16)
      .to(s, { recoilZ: 0, duration: 0.34, ease: "power2.out" }, 0.16)
      .to(s, { flashIntensity: 0, duration: 0.55, ease: "power3.out" }, 0.20);

    return () => tl.kill();
  }, [phase]);

  // Subtle pointer parallax
  useEffect(() => {
    const onMove = (e) => {
      pointerTarget.current.x = (e.clientX / window.innerWidth - 0.5) * 2;
      pointerTarget.current.y = (e.clientY / window.innerHeight - 0.5) * 2;
    };
    window.addEventListener("pointermove", onMove, { passive: true });
    return () => window.removeEventListener("pointermove", onMove);
  }, []);

  useFrame((state, delta) => {
    const s = animState.current;
    if (!groupRef.current) return;

    const t = state.clock.elapsedTime;
    const idleOscY = !s.paused && !reducedMotion ? Math.sin(t * 0.42) * 0.18 : 0;
    const idleOscX = !s.paused && !reducedMotion ? Math.sin(t * 0.31) * 0.035 : 0;
    const floatY = !reducedMotion ? Math.sin(t * 0.8) * 0.028 : 0;

    const targetRotY = s.rotY + idleOscY + (s.paused ? 0 : pointerTarget.current.x * 0.11);
    const targetRotX = s.rotX + idleOscX + (s.paused ? 0 : pointerTarget.current.y * 0.05);

    const k = Math.min(1, delta * 5.0);
    groupRef.current.rotation.y = THREE.MathUtils.lerp(groupRef.current.rotation.y, targetRotY, k);
    groupRef.current.rotation.x = THREE.MathUtils.lerp(groupRef.current.rotation.x, targetRotX, k);
    groupRef.current.position.y = floatY;
    groupRef.current.position.z = s.camZ + s.recoilZ;

    // Physical shutter button depression along Blender exported local Y-up axis
    if (shutterRef.current && shutterBaseY.current !== null) {
      shutterRef.current.position.y = shutterBaseY.current - s.shutterPress * 0.032;
    }

    // Synchronized optical flash emitter inside the lens barrel
    if (flashCoreRef.current && flashMatRef.current) {
      const f = s.flashIntensity;
      const sc = f > 0.01 ? 0.85 + f * 0.35 : 0.001;
      flashCoreRef.current.scale.set(sc, sc, sc);
      flashMatRef.current.emissiveIntensity = f * 26.0;
    }

    if (flashLightRef.current) {
      flashLightRef.current.intensity = s.flashIntensity * 32.0;
    }
  });

  const handlePointerOver = useCallback(() => {
    if (phase === "ready") document.body.style.cursor = "pointer";
  }, [phase]);

  const handlePointerOut = useCallback(() => {
    document.body.style.cursor = "";
  }, []);

  return (
    <group
      ref={groupRef}
      scale={1.08}
      onClick={(e) => {
        e.stopPropagation();
        if (phase === "ready") onCapture();
      }}
      onPointerOver={handlePointerOver}
      onPointerOut={handlePointerOut}
    >
      <primitive object={clonedScene} />
    </group>
  );
}

/** Studio Camera Framing adjusts cleanly for desktop, tablet, and narrow mobile viewports */
function ResponsiveCameraRig() {
  const { camera, size } = useThree();
  useEffect(() => {
    const aspect = size.width / Math.max(1, size.height);
    if (aspect < 0.72) {
      camera.position.set(0, 0.28, 6.1);
      camera.fov = 38;
    } else if (aspect < 1.1) {
      camera.position.set(0, 0.22, 4.9);
      camera.fov = 36;
    } else {
      camera.position.set(0, 0.18, 4.15);
      camera.fov = 34;
    }
    camera.lookAt(0, 0.05, 0);
    camera.updateProjectionMatrix();
  }, [camera, size.width, size.height]);
  return null;
}

class CanvasErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    return this.props.children;
  }
}

export default function CameraIntro({ onComplete }) {
  const [phase, setPhase] = useState("entering"); // entering -> ready -> capturing -> stacking -> exiting
  const [soundOn, setSoundOn] = useState(true);
  const [visibleCount, setVisibleCount] = useState(0);
  const [webglFailed, setWebglFailed] = useState(false);

  const lockedRef = useRef(false);
  const flashOverlayRef = useRef(null);
  const lensGlowRef = useRef(null);
  const sceneWrapRef = useRef(null);
  const introRootRef = useRef(null);
  const flashLightRef = useRef(null);
  const timersRef = useRef([]);

  const reducedMotion = useMemo(() => {
    if (typeof window === "undefined") return false;
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }, []);

  const clearTimers = useCallback(() => {
    timersRef.current.forEach((id) => clearTimeout(id));
    timersRef.current = [];
  }, []);

  useEffect(() => {
    return () => {
      document.body.style.cursor = "";
      clearTimers();
    };
  }, [clearTimers]);

  // Phase 1 -> Phase 2 -> Ready to capture
  useEffect(() => {
    if (reducedMotion) {
      setPhase("ready");
      return;
    }
    const t1 = setTimeout(() => {
      setPhase("ready");
    }, 1800);
    timersRef.current.push(t1);
    return () => clearTimeout(t1);
  }, [reducedMotion]);

  const finishIntro = useCallback(() => {
    if (phase === "exiting") return;
    clearTimers();
    cameraAudio.play("transitionAir");
    setPhase("exiting");
    gsap.to(introRootRef.current, {
      opacity: 0,
      duration: reducedMotion ? 0.2 : 0.85,
      ease: "power3.inOut",
      onComplete: () => {
        document.body.style.cursor = "";
        onComplete();
      },
    });
  }, [phase, clearTimers, reducedMotion, onComplete]);

  // Main Shutter Click -> Flash -> Uploaded Photo Stacking Timeline (GSAP master controller!)
  const handleCapture = useCallback(() => {
    if (lockedRef.current || phase === "capturing" || phase === "stacking" || phase === "exiting") {
      return;
    }
    lockedRef.current = true;
    cameraAudio.unlock();
    cameraAudio.play("focusMove");
    setPhase("capturing");

    const tl = gsap.timeline();

    // Crisp shutter click & lens flash synchronized at +0.10s
    tl.call(
      () => {
        cameraAudio.play("shutterClick");
        cameraAudio.play("flashPop");
      },
      [],
      0.09
    );

    // Subtle lens optical glow pulse
    if (lensGlowRef.current) {
      tl.fromTo(
        lensGlowRef.current,
        { opacity: 0, scale: 0.4 },
        { opacity: 0.95, scale: 1.55, duration: 0.08, ease: "power3.out" },
        0.10
      ).to(
        lensGlowRef.current,
        { opacity: 0, scale: 2.1, duration: 0.55, ease: "power3.out" },
        0.18
      );
    }

    // Controlled, comfortable single white flash blink overlay (never strobing)
    if (flashOverlayRef.current) {
      tl.fromTo(
        flashOverlayRef.current,
        { opacity: 0 },
        { opacity: reducedMotion ? 0.45 : 0.92, duration: 0.06, ease: "power4.out" },
        0.12
      ).to(
        flashOverlayRef.current,
        { opacity: 0, duration: 0.68, ease: "power2.out" },
        0.19
      );
    }

    // Fade 3D camera gracefully back into darkness as prints materialize
    if (sceneWrapRef.current) {
      tl.to(
        sceneWrapRef.current,
        { opacity: 0.14, scale: 0.95, duration: 0.95, ease: "power3.inOut" },
        0.26
      );
    }

    // Transition to photo stacking sequence
    tl.call(() => setPhase("stacking"), [], 0.28);

    // Reveal all 7 uploaded photographs one by one with natural staggered rhythm
    PHOTO_ARCHIVE.forEach((_, idx) => {
      const revealAt = 300 + idx * 420;
      const tid = setTimeout(() => {
        setVisibleCount(idx + 1);
        if (idx > 0 && idx < PHOTO_ARCHIVE.length) {
          cameraAudio.play("shutterSoft");
        }
      }, revealAt);
      timersRef.current.push(tid);
    });

    // Smoothly auto-enter homepage after viewer enjoys the final layered composition
    const endTid = setTimeout(() => {
      finishIntro();
    }, 300 + PHOTO_ARCHIVE.length * 420 + 2100);
    timersRef.current.push(endTid);
  }, [phase, reducedMotion, finishIntro]);

  const toggleSound = () => {
    const next = cameraAudio.toggle();
    setSoundOn(next);
  };

  return (
    <div
      ref={introRootRef}
      className="fixed inset-0 z-50 overflow-hidden bg-[#050505] text-white"
      aria-label="Cinematic 3D Camera Experience"
    >
      {/* Subtle top-left audio & top-right skip controls */}
      <div className="pointer-events-none fixed inset-x-0 top-0 z-[70] flex items-center justify-between px-6 py-6 sm:px-10">
        <button
          type="button"
          onClick={toggleSound}
          aria-label={soundOn ? "Mute camera sounds" : "Enable camera sounds"}
          className="pointer-events-auto inline-flex items-center gap-2 rounded-full border border-white/15 bg-black/45 px-4 py-2 text-[11px] uppercase tracking-[0.22em] text-white/80 backdrop-blur-md transition hover:border-[#C8AD7E]/60 hover:text-white"
        >
          {soundOn ? <Volume2 className="h-3.5 w-3.5 text-[#C8AD7E]" /> : <VolumeX className="h-3.5 w-3.5 text-white/50" />}
          <span>{soundOn ? "Sound On" : "Muted"}</span>
        </button>

        <button
          type="button"
          onClick={finishIntro}
          className="pointer-events-auto inline-flex items-center gap-2 text-[11px] uppercase tracking-[0.24em] text-white/65 transition hover:text-[#C8AD7E]"
        >
          <span>Skip Intro</span>
          <ArrowRight className="h-3.5 w-3.5" />
        </button>
      </div>

      {/* Subtle studio radial vignette behind the 3D DSLR */}
      <div
        className="pointer-events-none absolute inset-0"
        style={{
          background:
            "radial-gradient(circle at 50% 48%, rgba(42, 37, 29, 0.34) 0%, rgba(12, 12, 14, 0.88) 46%, #050505 82%)",
        }}
      />

      {/* 3D DSLR Camera Canvas (Blender 5.3 GLB) */}
      <div
        ref={sceneWrapRef}
        className="absolute inset-0 transition-opacity duration-1000"
        style={{ opacity: phase === "entering" ? 0.02 : 1 }}
      >
        {!webglFailed ? (
          <CanvasErrorBoundary
            fallback={
              <div className="flex h-full w-full flex-col items-center justify-center px-6 text-center">
                <p className="font-serif text-3xl text-white sm:text-4xl">{STUDIO_PROFILE.brandName}</p>
                <p className="mt-3 max-w-md text-xs uppercase tracking-[0.24em] text-[#A0A0A0]">
                  Capture sequence ready
                </p>
              </div>
            }
          >
            <Canvas
              dpr={[1, 1.8]}
              camera={{ position: [0, 0.18, 4.15], fov: 34, near: 0.1, far: 40 }}
              gl={{
                antialias: true,
                alpha: true,
                powerPreference: "high-performance",
                toneMapping: THREE.ACESFilmicToneMapping,
                toneMappingExposure: 1.18,
              }}
              onCreated={({ gl }) => {
                gl.domElement.addEventListener("webglcontextlost", () => setWebglFailed(true));
              }}
            >
              <color attach="background" args={["#050505"]} />
              <ResponsiveCameraRig />

              {/* Dark cinematic studio lighting rig */}
              <ambientLight intensity={0.22} color="#fff9f0" />
              <directionalLight position={[-3.6, 3.4, 4.2]} intensity={2.2} color="#fff5e4" />
              <directionalLight position={[4.2, 2.5, -2.8]} intensity={2.6} color="#dce8ff" />
              <directionalLight position={[0.4, 4.8, 0.6]} intensity={1.5} color="#f5e6c8" />
              <pointLight ref={flashLightRef} position={[0.12, 0.0, 2.1]} intensity={0} distance={9} color="#fffaf0" />

              {/* Procedural softbox reflections for realistic metallic body & emerald AR lens glass */}
              <Environment resolution={256} frames={1}>
                <Lightformer form="rect" intensity={2.4} position={[-4, 3, 4]} scale={[5, 3, 1]} target={[0, 0, 0]} color="#fff5e6" />
                <Lightformer form="rect" intensity={2.8} position={[5, 2, -2]} scale={[4, 5, 1]} target={[0, 0, 0]} color="#e4edff" />
                <Lightformer form="ring" intensity={1.8} position={[0, 5, 0]} rotation={[Math.PI / 2, 0, 0]} scale={5} color="#e8d3ab" />
                <Lightformer form="rect" intensity={1.1} position={[2, -3, 3]} scale={[6, 2, 1]} target={[0, 0, 0]} color="#b8c6d8" />
              </Environment>

              <Suspense fallback={null}>
                <DSLRCameraModel
                  phase={phase}
                  onCapture={handleCapture}
                  flashLightRef={flashLightRef}
                  reducedMotion={reducedMotion}
                />
                <ContactShadows
                  position={[0, -0.78, 0]}
                  opacity={0.48}
                  scale={6.5}
                  blur={2.8}
                  far={3.5}
                  color="#000000"
                />
                {!reducedMotion && <StudioParticles count={85} />}
              </Suspense>
            </Canvas>
          </CanvasErrorBoundary>
        ) : (
          <div className="flex h-full w-full items-center justify-center">
            <div className="h-44 w-44 rounded-full border border-[#C8AD7E]/40 bg-black/50 shadow-[0_0_90px_rgba(200,173,126,0.18)]" />
          </div>
        )}
      </div>

      {/* Subtle lens optical flash glow centered on the barrel */}
      <div
        ref={lensGlowRef}
        className="pointer-events-none fixed left-1/2 top-1/2 z-[55] h-[360px] w-[360px] -translate-x-1/2 -translate-y-1/2 rounded-full opacity-0"
        style={{
          background:
            "radial-gradient(circle, rgba(255,253,245,0.95) 0%, rgba(255,246,224,0.52) 28%, rgba(200,173,126,0.18) 54%, rgba(5,5,5,0) 76%)",
        }}
      />

      {/* Minimal interactive capture cue before click */}
      {(phase === "entering" || phase === "ready") && (
        <div
          className={`pointer-events-none fixed inset-x-0 bottom-10 z-[60] flex flex-col items-center justify-center px-6 text-center transition-opacity duration-1000 ${
            phase === "ready" ? "opacity-100" : "opacity-0"
          }`}
        >
          <button
            type="button"
            onClick={handleCapture}
            className="pointer-events-auto group inline-flex items-center gap-4 rounded-full border border-[#C8AD7E]/45 bg-black/55 px-7 py-3.5 text-[11px] uppercase tracking-[0.28em] text-white backdrop-blur-md transition duration-300 hover:border-[#C8AD7E] hover:bg-[#C8AD7E]/15"
          >
            <span className="relative flex h-2.5 w-2.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[#C8AD7E] opacity-70" />
              <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-[#C8AD7E]" />
            </span>
            <span>Click to Capture</span>
          </button>
          <p className="mt-4 text-[10px] uppercase tracking-[0.26em] text-[#A0A0A0]/75">
            Tap the shutter button or lens to release
          </p>
        </div>
      )}

      {/* Layered Floating Photographic Print Stack (ALL 7 ACTUAL UPLOADED PHOTOS, natural aspect ratios) */}
      {phase === "stacking" && (
        <div className="absolute inset-0 z-[62] flex items-center justify-center overflow-hidden px-4">
          <div className="relative h-full w-full max-w-6xl" style={{ perspective: "1400px" }}>
            {PHOTO_ARCHIVE.map((photo, index) => {
              const isVisible = index < visibleCount;
              const { x, y, rotate, scale, z } = photo.stack;
              return (
                <figure
                  key={photo.id}
                  style={{
                    zIndex: z,
                    left: "50%",
                    top: "50%",
                    width: "clamp(155px, 21vw, 285px)",
                    aspectRatio: `${photo.width} / ${photo.height}`,
                    transform: isVisible
                      ? `translate(-50%, -50%) translate3d(${x}vw, ${y}vh, ${index * 14}px) rotate(${rotate}deg) scale(${scale})`
                      : `translate(-50%, -50%) translate3d(0px, 28px, -180px) rotate(${rotate * 1.4}deg) scale(0.42)`,
                    opacity: isVisible ? 1 : 0,
                    transition:
                      "transform 0.92s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.65s ease-out",
                    boxShadow:
                      "0 28px 70px rgba(0, 0, 0, 0.82), 0 8px 22px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(255,255,255,0.08)",
                  }}
                  className="pointer-events-none absolute bg-[#121212] p-1.5 sm:p-2"
                >
                  <img
                    src={photo.src}
                    alt={photo.title}
                    className="h-full w-full object-cover"
                    loading="eager"
                    decoding="async"
                  />
                  <div className="flex items-center justify-between px-1 pt-1.5 text-[9px] uppercase tracking-[0.2em] text-[#A0A0A0]/90">
                    <span>{photo.frameLabel}</span>
                    <span className="text-[#C8AD7E]">{photo.category}</span>
                  </div>
                </figure>
              );
            })}
          </div>

          {/* Subtle Enter Portfolio action once prints begin landing */}
          {visibleCount >= 2 && (
            <button
              type="button"
              onClick={finishIntro}
              className="fixed bottom-8 left-1/2 z-[72] inline-flex -translate-x-1/2 items-center gap-3 rounded-full border border-[#C8AD7E]/50 bg-black/70 px-6 py-2.5 text-[11px] uppercase tracking-[0.26em] text-white backdrop-blur-md transition hover:border-[#C8AD7E] hover:bg-[#C8AD7E] hover:text-black"
            >
              <span>Enter Portfolio</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      )}

      {/* Fullscreen synchronized white camera flash overlay (single smooth blink) */}
      <div
        ref={flashOverlayRef}
        className="pointer-events-none fixed inset-0 z-[80] bg-[#fffdf8] opacity-0"
      />
    </div>
  );
}

useGLTF.preload(GLB_URL);
