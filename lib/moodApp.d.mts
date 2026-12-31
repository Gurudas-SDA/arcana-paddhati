import type { Section } from "./book";

export const MOOD_MAP: Record<string, string[]>;
export const END: string;
export const RETELL_WINDOW: string;
export function moodTarget(sectionId: string, idx: number): { sub: string; idx: number } | null;
export function applyMoodApp(section: Section, retell: string[] | undefined, map?: string[]): Section;
export function retellText(retell: string[] | undefined): string;
