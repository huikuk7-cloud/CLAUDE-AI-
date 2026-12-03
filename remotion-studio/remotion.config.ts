import fs from "fs";
import { Config } from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setChromiumOpenGlRenderer("angle");
// Cloud container: reuse the preinstalled Chromium if present
if (fs.existsSync("/opt/pw-browsers/chromium")) Config.setBrowserExecutable("/opt/pw-browsers/chromium");
