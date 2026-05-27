import json
import urllib.request
import urllib.parse
import requests
from io import BytesIO
import base64

# Kivy Framework Imports
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image as KivyImage
from kivy.core.image import Image as CoreImage
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserIconView

# Android Voice Components Fallback (Same as before)
try:
    from jnius import autoclass
    android_voice = True
except:
    android_voice = False

API_KEY = 'AIzaSyCepEyG9bEgY0Tvb2UUbgvzqxhyIf4PUrU'
GEMINI_VISION_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

class JarvisApp(App):
    def build(self):
        self.title = "JARVIS VISION AI"
        self.uploaded_image_base64 = None
        
        # Main Layout
        main_layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        
        # 1. Output Label
        self.output_label = Label(
            text="JARVIS: Advanced protocols online, Sir. Speak, upload image or type.",
            size_hint_y=0.2,
            text_size=(400, None),
            halign='left',
            valign='top'
        )
        main_layout.add_widget(self.output_label)
        
        # 2. Image Display Area (App ke andar hi photo dikhegi)
        self.img_display = KivyImage(size_hint_y=0.55)
        main_layout.add_widget(self.img_display)
        
        # 3. Bottom Controls Row (Input + Buttons)
        input_layout = BoxLayout(orientation='horizontal', size_hint_y=0.25, spacing=10)
        
        # Advanced Input Box (Larger hint)
        self.user_input = TextInput(
            hint_text="Talk to Jarvis, Sir...\n(Mention 'upload' to pick photo)",
            multiline=True,
            size_hint_x=0.45
        )
        
        # New Upload Button
        upload_btn = Button(
            text="🖼️ UPLOAD\nIMAGE",
            background_color=(0.9, 0.4, 0, 1), # Orange for Upload
            size_hint_x=0.15,
            multiline=True
        )
        upload_btn.bind(on_press=self.open_file_manager)
        
        # Mic Button (Still dummy inside Pydroid)
        mic_btn = Button(
            text="🎤 MIC",
            background_color=(0, 0.8, 0.4, 1), # Green for Mic
            size_hint_x=0.2
        )
        mic_btn.bind(on_press=self.start_voice_input)
        
        send_btn = Button(
            text="SEND",
            background_color=(0, 0.6, 0.9, 1), # Iron Man Blue
            size_hint_x=0.2
        )
        send_btn.bind(on_press=self.process_request)
        
        input_layout.add_widget(self.user_input)
        input_layout.add_widget(upload_btn)
        input_layout.add_widget(mic_btn)
        input_layout.add_widget(send_btn)
        
        main_layout.add_widget(input_layout)
        return main_layout

    def open_file_manager(self, instance):
        content = BoxLayout(orientation='vertical')
        filechooser = FileChooserIconView(path='.')
        content.add_widget(filechooser)
        
        def select_file(*args):
            selection = filechooser.selection
            if selection:
                file_path = selection[0]
                self.load_image_to_app(file_path)
                popup.dismiss()
        
        btn_select = Button(text="Select", size_hint_y=0.2)
        btn_select.bind(on_press=select_file)
        content.add_widget(btn_select)
        
        popup = Popup(title="Choose Image, Sir", content=content, size_hint=(0.9, 0.9))
        popup.open()

    def load_image_to_app(self, file_path):
        try:
            # Display image in UI
            self.img_display.source = file_path
            
            # Read and encode image for Gemini
            with open(file_path, "rb") as image_file:
                self.uploaded_image_base64 = base64.b64encode(image_file.read()).decode('utf-8')
            
            self.output_label.text = f"JARVIS: Image loaded, Sir. Give me instructions below."
        except Exception as e:
            self.output_label.text = f"JARVIS: System failure during file read, Sir."

    def start_voice_input(self, instance):
        self.output_label.text = "JARVIS: Continuous listening not active in testing, Sir. Using internal keyboard mic..."

    def process_request(self, instance):
        query = self.user_input.text.strip()
        if not query and not self.uploaded_image_base64:
            return
            
        self.user_input.text = "" 
        self.output_label.text = "JARVIS: Processing, Sir..."
        Clock.schedule_once(lambda dt: self.run_advanced_ai_logic(query), 0.1)

    def run_advanced_ai_logic(self, query):
        try:
            # Use appropriate Gemini Endpoint
            if self.uploaded_image_base64:
                # ---------------- VISION MODE (Multi-Modal) ----------------
                payload = {
                    "contents": [{
                        "parts": [
                            {"text": f"You are JARVIS, an advanced AI. Analyze this image and instructions: {query or 'Analyze this photo for me, Sir.'}"},
                            {"inline_data": {"mime_type": "image/png", "data": self.uploaded_image_base64}}
                        ]
                    }]
                }
                # Reset uploaded image after sending
                self.uploaded_image_base64 = None
                
                req = urllib.request.Request(
                    GEMINI_VISION_URL, 
                    data=json.dumps(payload).encode('utf-8'), 
                    headers={'Content-Type': 'application/json'}
                )
                
                with urllib.request.urlopen(req) as response:
                    res_data = json.loads(response.read().decode('utf-8'))
                    reply = res_data['candidates'][0]['content']['parts'][0]['text']
                    self.output_label.text = f"JARVIS: {reply}"
                
                # Image editing is complex and requires specialized APIs. 
                # Gemini analyzing is step 1.
                
            elif any(x in query.lower() for x in ["photo", "image", "banao", "generate"]):
                # ---------------- IMAGE GENERATION MODE (Same as before) ----------------
                self.output_label.text = "JARVIS: Creating image, Sir..."
                prompt_encoded = urllib.parse.quote(query)
                image_url = f"https://image.pollinations.ai/p/{prompt_encoded}?width=512&height=512&nologo=true"
                response = requests.get(image_url)
                data = BytesIO(response.content)
                im = CoreImage(data, ext="png")
                self.img_display.texture = im.texture
                self.output_label.text = "JARVIS: Image rendered on screen, Sir."
                
            else:
                # ---------------- CHAT MODE (Same as before) ----------------
                payload = {
                    "contents": [{
                        "parts": [{"text": f"You are JARVIS, personal AI. Converse with 'Sir': {query}"}]
                    }]
                }
                req = urllib.request.Request(
                    GEMINI_VISION_URL, # Gemini-flash works for both
                    data=json.dumps(payload).encode('utf-8'), 
                    headers={'Content-Type': 'application/json'}
                )
                with urllib.request.urlopen(req) as response:
                    res_data = json.loads(response.read().decode('utf-8'))
                    reply = res_data['candidates'][0]['content']['parts'][0]['text']
                    self.output_label.text = f"JARVIS: {reply}"
                    
        except Exception as e:
            self.output_label.text = f"JARVIS: Vision sub-routine glitched, Sir."

if __name__ == '__main__':
    JarvisApp().run()
