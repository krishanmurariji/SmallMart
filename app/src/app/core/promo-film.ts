import { Component, ElementRef, OnDestroy, afterNextRender, signal, viewChild } from '@angular/core';
import { AppIcon } from './icon';

interface Cut {
  key: '9x16' | '4x5' | '1x1' | '16x9';
  /** width / height of the video */
  ratio: number;
  /** used while the screen is narrower than this (width / height) */
  below: number;
}

/** Each shape of the promo has its own layout, so no screen gets a cropped or letterboxed film. */
const CUTS: Cut[] = [
  { key: '9x16', ratio: 9 / 16, below: 0.7 },
  { key: '4x5', ratio: 4 / 5, below: 0.95 },
  { key: '1x1', ratio: 1, below: 1.3 },
  { key: '16x9', ratio: 16 / 9, below: Infinity },
];

const pick = (): Cut => {
  const aspect = typeof window === 'undefined' ? 16 / 9 : window.innerWidth / Math.max(1, window.innerHeight);
  return CUTS.find((c) => aspect < c.below)!;
};

/**
 * The promo film on the website. It picks the cut that matches the screen's shape (phone, tablet, square, desktop),
 * swaps cut if the window changes shape, and plays muted only while on screen, so it costs no data until seen.
 */
@Component({
  selector: 'app-promo-film',
  imports: [AppIcon],
  template: `
    <figure class="film" [style.--ratio]="cut().ratio" [class.playing]="playing()">
      <video #video [src]="src()" [poster]="poster()" muted playsinline loop preload="none" [muted]="muted()"
        (play)="playing.set(true)" (pause)="playing.set(false)" aria-label="Small Mart promo film"></video>
      @if (!playing()) {
        <button type="button" class="film-play" (click)="play()" aria-label="Play the film"><app-icon name="play" weight="fill" /></button>
      }
      <div class="film-bar">
        <button type="button" (click)="toggle()" [attr.aria-label]="playing() ? 'Pause' : 'Play'">
          <app-icon [name]="playing() ? 'pause' : 'play'" weight="fill" />
        </button>
        <button type="button" (click)="muted.set(!muted())" [attr.aria-label]="muted() ? 'Turn sound on' : 'Turn sound off'">
          <app-icon [name]="muted() ? 'speaker-slash' : 'speaker-high'" />{{ muted() ? 'Sound off' : 'Sound on' }}
        </button>
      </div>
    </figure>
  `,
})
export class PromoFilm implements OnDestroy {
  private readonly video = viewChild.required<ElementRef<HTMLVideoElement>>('video');
  protected readonly cut = signal<Cut>(pick());
  protected readonly muted = signal(true);
  protected readonly playing = signal(false);
  protected readonly src = () => `landing/video/promo-${this.cut().key}.mp4`;
  protected readonly poster = () => `landing/video/promo-${this.cut().key}.jpg`;

  private readonly still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  private observer?: IntersectionObserver;
  private visible = false;
  private resizeTimer?: ReturnType<typeof setTimeout>;
  private readonly onResize = () => {
    clearTimeout(this.resizeTimer);
    this.resizeTimer = setTimeout(() => this.reshape(), 250);
  };

  constructor() {
    afterNextRender(() => {
      window.addEventListener('resize', this.onResize);
      if (typeof IntersectionObserver !== 'function') return;
      this.observer = new IntersectionObserver(
        ([entry]) => {
          this.visible = entry.isIntersecting;
          // Plays by itself only while at least 40% is on screen, and never for people who ask for less motion.
          if (this.visible && !this.still) void this.video().nativeElement.play().catch(() => undefined);
          if (!this.visible) this.video().nativeElement.pause();
        },
        { threshold: 0.4 },
      );
      this.observer.observe(this.video().nativeElement);
    });
  }

  ngOnDestroy(): void {
    this.observer?.disconnect();
    window.removeEventListener('resize', this.onResize);
    clearTimeout(this.resizeTimer);
  }

  protected play(): void {
    void this.video().nativeElement.play().catch(() => undefined);
  }

  protected toggle(): void {
    const v = this.video().nativeElement;
    if (v.paused) void v.play().catch(() => undefined);
    else v.pause();
  }

  /** Switches to the cut for the new screen shape, carrying on from the same moment. */
  private reshape(): void {
    const next = pick();
    if (next.key === this.cut().key) return;
    const v = this.video().nativeElement;
    const at = v.currentTime, wasPlaying = !v.paused;
    this.cut.set(next);
    setTimeout(() => {
      v.load();
      v.addEventListener('loadedmetadata', () => (v.currentTime = at), { once: true });
      if (wasPlaying) void v.play().catch(() => undefined);
    });
  }
}
