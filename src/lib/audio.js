import { Howl, Howler } from "howler";

class CameraAudioManager {
  constructor() {
    this.enabled = true;
    this.initialized = false;
    this.sounds = {};
  }

  init() {
    if (this.initialized) return;
    this.initialized = true;
    this.sounds = {
      shutterClick: new Howl({
        src: ["/audio/shutter_click.wav"],
        volume: 0.58,
        preload: true,
      }),
      shutterSoft: new Howl({
        src: ["/audio/shutter_soft.wav"],
        volume: 0.24,
        preload: true,
      }),
      focusMove: new Howl({
        src: ["/audio/focus_move.wav"],
        volume: 0.26,
        preload: true,
      }),
      flashPop: new Howl({
        src: ["/audio/flash_pop.wav"],
        volume: 0.34,
        preload: true,
      }),
      transitionAir: new Howl({
        src: ["/audio/transition_air.wav"],
        volume: 0.22,
        preload: true,
      }),
    };
  }

  unlock() {
    this.init();
    if (Howler.ctx && Howler.ctx.state === "suspended") {
      Howler.ctx.resume().catch(() => {});
    }
  }

  setEnabled(value) {
    this.enabled = value;
    Howler.mute(!value);
  }

  toggle() {
    this.setEnabled(!this.enabled);
    return this.enabled;
  }

  play(key) {
    if (!this.enabled) return;
    this.unlock();
    const sound = this.sounds[key];
    if (sound) {
      sound.play();
    }
  }
}

export const cameraAudio = new CameraAudioManager();
