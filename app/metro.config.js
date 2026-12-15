// Learn more: https://docs.expo.dev/guides/customizing-metro
const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);
// YOLO model bundled as an asset (assets/models/yolov8n.tflite)
config.resolver.assetExts.push('tflite');

module.exports = config;
