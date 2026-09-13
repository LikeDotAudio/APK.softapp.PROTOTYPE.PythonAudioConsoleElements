"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.KnobComponent = void 0;
class KnobComponent {
    container;
    minVal;
    maxVal;
    currentVal;
    label;
    unit;
    onChange;
    knobElem = null;
    valueDisplay = null;
    isDragging = false;
    startY = 0;
    startValue = 0;
    constructor(container, label, minVal, maxVal, initialVal, unit, onChange) {
        this.container = container;
        this.label = label;
        this.minVal = minVal;
        this.maxVal = maxVal;
        this.currentVal = initialVal;
        this.unit = unit;
        this.onChange = onChange;
        this.render();
    }
    render() {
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
            if (!this.isDragging)
                return;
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
    setValue(val) {
        this.currentVal = val;
        this.updateRotation();
        this.onChange(val);
    }
    updateRotation() {
        if (!this.knobElem || !this.valueDisplay)
            return;
        const pct = (this.currentVal - this.minVal) / (this.maxVal - this.minVal);
        const angle = -135 + pct * 270;
        this.knobElem.style.transform = `rotate(${angle}deg)`;
        const valFormatted = this.currentVal >= 0 ? `+${this.currentVal.toFixed(1)}` : this.currentVal.toFixed(1);
        this.valueDisplay.textContent = `${valFormatted}${this.unit}`;
    }
}
exports.KnobComponent = KnobComponent;
