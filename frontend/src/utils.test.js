import { afterEach, expect, test, vi } from "vitest";
import { currentPosition } from "./utils.js";

// Put the real clock back after each test.
afterEach(() => vi.restoreAllMocks());

test("paused: the position stays where it was", () => {
  const playback = { is_playing: false, position: 30, updated_at: 1000 };
  expect(currentPosition(playback)).toBe(30);
});

test("playing: adds the time passed since updated_at", () => {
  vi.spyOn(Date, "now").mockReturnValue(1010 * 1000); // fake clock: 10 s after updated_at (in ms)
  const playback = { is_playing: true, position: 30, updated_at: 1000 };
  expect(currentPosition(playback)).toBe(40);
});

test("playing from the start: position 0 plus the time passed", () => {
  vi.spyOn(Date, "now").mockReturnValue(1003.5 * 1000);
  const playback = { is_playing: true, position: 0, updated_at: 1000 };
  expect(currentPosition(playback)).toBe(3.5);
});
