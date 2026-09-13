import { KnobChangeCallback } from '../types.js';

export class KnobComponent {
    private container: HTMLElement;
    private minVal: number;
    private maxVal: number;
    private currentVal: number;
    private label: string;
    private unit: string;
    private onChange: KnobChangeCallback;

    private knobElem: HTMLElement | null = null;
    private valueDisplay: HTMLElement | null = null;
    private isDragging = false;
    private startY = 0;
    private startValue = 0;

    constructor(
        container: HTMLElement,
        label: string,
        minVal: number,
        maxVal: number,
        initialVal: number,
        unit: string,
        onChange: KnobChangeCallback
    ) {
        this.container = container;
        this.label = label;
        this.minVal = minVal;
        this.maxVal = maxVal;
        this.currentVal = initialVal;
        this.unit = unit;
        this.onChange = onChange;

        this.render();
    }

    private render(): void {
        const wrapper = document.createElement('div');
        wrapper.className = 'console-knob-wrapper';

        const labelElem = document.createElement('div');
        labelElem.className = 'console-knob-label';
        labelElem.textContent = this.label;

        const knobContainer = document.createElement('div');
        knobContainer.className = 'console-knob-dial';

        const indicator = document.createElement('div');
        indicator.className = 'console-knob-indicator';
        knobContainer.appendChild(indicator);
        this.knobElem = knobContainer;

        const valElem = document.createElement('div');
        valElem.className = 'console-knob-val';
        this.valueDisplay = valElem;

        wrapper.appendChild(labelElem);
        wrapper.appendChild(knobContainer);
        wrapper.appendChild(valElem);
        this.container.appendChild(wrapper);

        this.updateRotation();

        // Mouse Drag Controls
        knobContainer.addEventListener('mousedown', (e) => {
            this.isDragging = true;
            this.startY = e.clientY;
            this.startValue = this.currentVal;
            document.body.style.cursor = 'ns-resize';
            e.preventDefault();
        });

        window.addEventListener('mousemove', (e) => {
            if (!this.isDragging) return;
            const deltaY = this.startY - e.clientY;
            const range = this.maxVal - this.minVal;
            const step = range / 200;
            let newVal = this.startValue + deltaY * step;
            newVal = Math.max(this.minVal, Math.min(this.maxVal, newVal));
            this.setValue(newVal);
        });

        window.addEventListener('mouseup', () => {
            if (this.isDragging) {
                this.isDragging = false;
                document.body.style.cursor = '';
            }
        });

        // Mouse Wheel
        knobContainer.addEventListener('wheel', (e) => {
            e.preventDefault();
            const delta = e.deltaY < 0 ? 1 : -1;
            const step = (this.maxVal - this.minVal) / 50;
            const newVal = Math.max(this.minVal, Math.min(this.maxVal, this.currentVal + delta * step));
            this.setValue(newVal);
        });
    }

    public setValue(val: number): void {
        this.currentVal = val;
        this.updateRotation();
        this.onChange(val);
    }

    private updateRotation(): void {
        if (!this.knobElem || !this.valueDisplay) return;
        const pct = (this.currentVal - this.minVal) / (this.maxVal - this.minVal);
        const angle = -135 + pct * 270;
        this.knobElem.style.transform = `rotate(${angle}deg)`;
        const valFormatted = this.currentVal >= 0 ? `+${this.currentVal.toFixed(1)}` : this.currentVal.toFixed(1);
        this.valueDisplay.textContent = `${valFormatted}${this.unit}`;
    }
}
