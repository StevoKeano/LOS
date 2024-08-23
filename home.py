# File: environment_check.py

import streamlit as st
import sys
import os
import subprocess

def run_command(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, shell=True)
        return result.stdout
    except Exception as e:
        return f"Error running command: {e}"

st.title("Environment Checker")

st.write(f"Python version: {sys.version}")
st.write(f"Python executable: {sys.executable}")

st.subheader("Installed Packages")
pip_list = run_command(f"{sys.executable} -m pip list")
st.code(pip_list)

st.subheader("Cartopy Information")
cartopy_info = run_command(f"{sys.executable} -m pip show cartopy")
if "Name: cartopy" in cartopy_info:
    st.success("Cartopy is installed")
    st.code(cartopy_info)
else:
    st.error("Cartopy is not installed")

st.subheader("Environment Variables")
env_vars = os.environ
for key, value in env_vars.items():
    st.write(f"{key}: {value}")

st.subheader("Directory Contents")
dir_contents = run_command("ls -la /mount/src/los")
st.code(dir_contents)

st.subheader("Requirements.txt Contents")
req_contents = run_command("cat /mount/src/los/requirements.txt")
st.code(req_contents)