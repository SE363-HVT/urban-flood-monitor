@echo off
title RadiNet SE363 - Demo Launcher
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_demo.ps1" %*
pause
