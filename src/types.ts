export interface ConsoleChannelState {
    gainDb: number;
    pan: number;
    eqHighDb: number;
    eqMidDb: number;
    eqLowDb: number;
    mute: boolean;
    solo: boolean;
    frequencyHz: number;
    waveform: OscillatorType | 'noise';
    isPlaying: boolean;
}

export type KnobChangeCallback = (value: number) => void;
export type FaderChangeCallback = (valueDb: number) => void;
export type ButtonToggleCallback = (active: boolean) => void;
