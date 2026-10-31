export class VUMeterComponent {
    private container: HTMLElement;
    private canvas: HTMLCanvasElement;
    private ctx: CanvasRenderingContext2D;
    private animationFrame: number | null = null;
    private getLevels: () => { peak: number; rms: number };

    constructor(container: HTMLElement, getLevels: () => { peak: number; rms: number }) {
        this.container = container;
        this.getLevels = getLevels;

        const wrapper = document.createElement('div');
        wrapper.className = 'console-vumeter-wrapper';

        this.canvas = document.createElement('canvas');
        this.canvas.width = 30;
        this.canvas.height = 200;
        this.canvas.className = 'console-vumeter-canvas';

        wrapper.appendChild(this.canvas);
        this.container.appendChild(wrapper);

        const context = this.canvas.getContext('2d');
        if (!context) throw new Error('Could not get 2d context for VU meter');
        this.ctx = context;

        this.start();
    }

    public start(): void {
        const loop = () => {
            this.draw();
            this.animationFrame = requestAnimationFrame(loop);
        };
        loop();
    }

    public stop(): void {
        if (this.animationFrame !== null) {
            cancelAnimationFrame(this.animationFrame);
            this.animationFrame = null;
        }
    }

    private draw(): void {
        const { width, height } = this.canvas;
        this.ctx.clearRect(0, 0, width, height);

        // Background
        this.ctx.fillStyle = '#111317';
        this.ctx.fillRect(0, 0, width, height);

        const { peak, rms } = this.getLevels();

        const numSegments = 24;
        const segHeight = (height - 10) / numSegments;

        for (let i = 0; i < numSegments; i++) {
            const pct = i / numSegments;
            const y = height - 5 - (i + 1) * segHeight;

            let color = '#2fbf5f'; // Green
            if (pct > 0.7) color = '#d29922'; // Amber: contracts/tokens/state.json "kinda" tone, not the brand accent (WS-07)
            if (pct > 0.88) color = '#d3222a'; // Red

            const isLitRms = rms >= pct;
            const isLitPeak = peak >= pct;

            this.ctx.fillStyle = isLitPeak ? color : (isLitRms ? color : '#1a1f26');
            this.ctx.globalAlpha = isLitPeak ? 1.0 : (isLitRms ? 0.8 : 0.2);

            this.ctx.fillRect(4, y, width - 8, segHeight - 2);
        }
        this.ctx.globalAlpha = 1.0;
    }
}
