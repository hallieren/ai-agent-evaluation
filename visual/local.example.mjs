// Copy to local.mjs (ignored by git) and fill in this machine's paths.
export const KIT = process.env.AIAE_KIT || '/path/to/AIAgentEvaluation-show/kit/kit.mjs'; // the channel's drawing kit
export const PW_ROOT = '/path/to/a/node_modules/';   // a folder that has playwright installed
export const CHROME = '/path/to/chrome-headless-shell'; // the Chromium playwright downloaded
