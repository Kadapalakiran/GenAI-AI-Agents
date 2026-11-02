import google.generativeai as genai

genai.configure(api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss")

for m in genai.list_models():
    print(m.name)