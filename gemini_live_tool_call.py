"""
Enhanced Gemini Live API Demo
Based on the original Google implementation with improvements
"""

import os
import asyncio
import base64
import io
import traceback
import json
import argparse
from datetime import datetime
from typing import Optional, Dict, Any

import cv2
import pyaudio
import PIL.Image
import mss
from google import genai
from google.genai import types

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Audio configuration
FORMAT = pyaudio.paInt16
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE = 1024

# Model configuration
MODEL = "models/gemini-2.5-flash-preview-native-audio-dialog"
DEFAULT_MODE = "camera"

# Initialize client
client = genai.Client(
    http_options={"api_version": "v1beta"},
    api_key=os.environ.get("GEMINI_API_KEY"),
)

# --- Tool Definition ---
def get_current_time():
    """Returns the current time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

tools = [
    types.Tool(google_search=types.GoogleSearch()),
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_current_time",
                description="Get the current time.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={},
                    required=[]
                )
            )
        ]
    ),
]

CONFIG = types.LiveConnectConfig(
    response_modalities=[
        "AUDIO",
        "TEXT",  # Added TEXT to receive function call responses
    ],
    media_resolution="MEDIA_RESOLUTION_MEDIUM",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Zephyr")
        )
    ),
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=25600,
        sliding_window=types.SlidingWindow(target_tokens=12800),
    ),
    tools=tools,
)

pya = pyaudio.PyAudio()

class AudioLoop:
    
    def __init__(self, video_mode=DEFAULT_MODE):
        self.video_mode = video_mode
        self.debug = False
        
        # Queues for different data streams
        self.audio_in_queue = None
        self.out_queue = None
        
        # Connection and tasks
        self.session = None
        self.audio_stream = None
        
        # Task references
        self.send_text_task = None
        self.receive_audio_task = None
        self.play_audio_task = None
        self.function_handler = {"get_current_time": get_current_time}
        
        # Stats tracking
        self.stats = {
            "frames_sent": 0,
            "audio_chunks_sent": 0,
            "messages_sent": 0,
            "responses_received": 0,
            "start_time": None
        }
        
        # Conversation log
        self.conversation_log = []
        
    def log(self, message: str, level: str = "INFO"):
        """Enhanced logging with timestamps"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
        if self.debug:
            self.conversation_log.append({
                "timestamp": timestamp,
                "level": level,
                "message": message
            })
    
    async def send_text(self):
        """Enhanced text input with commands"""
        self.log("💬 Text input ready. Type 'help' for commands.")
        
        while True:
            try:
                text = await asyncio.to_thread(
                    input,
                    "message > ",
                )
                
                if text.lower() == "q" or text.lower() == "quit":
                    self.log("👋 Quitting...")
                    break
                elif text.lower() == "help":
                    self.show_help()
                    continue
                elif text.lower() == "stats":
                    self.show_stats()
                    continue
                elif text.lower().startswith("save "):
                    filename = text[5:].strip() or f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    self.save_conversation(filename)
                    continue
                elif text.lower() == "clear":
                    os.system('cls' if os.name == 'nt' else 'clear')
                    continue
                
                if text.strip():
                    await self.session.send(input=text, end_of_turn=True)
                    self.stats["messages_sent"] += 1
                    self.log(f"📤 Sent: {text[:50]}{'...' if len(text) > 50 else ''}")
                    
            except KeyboardInterrupt:
                self.log("⚠️ Keyboard interrupt detected")
                break
            except Exception as e:
                self.log(f"❌ Error in text input: {e}", "ERROR")
    
    def show_help(self):
        """Show available commands"""
        help_text = """
🤖 Gemini Live Demo Commands:
────────────────────────────────
q, quit     - Exit the application
help        - Show this help message
stats       - Show session statistics
save [name] - Save conversation to file
clear       - Clear the screen

💡 Tips:
- Just type normally to chat with Gemini
- Gemini can see your camera/screen and hear you
- Try asking about what you're doing or what's on screen
        """
        print(help_text)
    
    def show_stats(self):
        """Show session statistics"""
        if self.stats["start_time"]:
            runtime = datetime.now() - self.stats["start_time"]
            runtime_str = str(runtime).split('.')[0]  # Remove microseconds
        else:
            runtime_str = "Not started"
            
        stats_text = f"""
📊 Session Statistics:
────────────────────────
🕐 Runtime: {runtime_str}
📹 Video frames sent: {self.stats['frames_sent']}
🎵 Audio chunks sent: {self.stats['audio_chunks_sent']}
💬 Messages sent: {self.stats['messages_sent']}
🤖 Responses received: {self.stats['responses_received']}
        """
        print(stats_text)
    
    def save_conversation(self, filename: str):
        """Save conversation log to file"""
        try:
            with open(filename, 'w') as f:
                json.dump({
                    "session_stats": self.stats,
                    "conversation_log": self.conversation_log,
                    "saved_at": datetime.now().isoformat()
                }, f, indent=2, default=str)
            self.log(f"💾 Conversation saved to {filename}")
        except Exception as e:
            self.log(f"❌ Failed to save conversation: {e}", "ERROR")
    
    def _get_frame(self, cap):
        """Enhanced frame capture with error handling"""
        try:
            ret, frame = cap.read()
            if not ret:
                self.log("⚠️ Failed to read frame from camera", "WARNING")
                return None
                
            # Convert BGR to RGB for proper color display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = PIL.Image.fromarray(frame_rgb)
            img.thumbnail([1024, 1024])

            # Convert to base64
            image_io = io.BytesIO()
            img.save(image_io, format="jpeg")
            image_io.seek(0)

            mime_type = "image/jpeg"
            image_bytes = image_io.read()
            
            self.stats["frames_sent"] += 1
            
            return {
                "mime_type": mime_type, 
                "data": base64.b64encode(image_bytes).decode()
            }
            
        except Exception as e:
            self.log(f"❌ Error capturing frame: {e}", "ERROR")
            return None

    async def get_frames(self):
        """Enhanced frame capture with better error handling"""
        try:
            self.log("📹 Starting camera capture...")
            cap = await asyncio.to_thread(cv2.VideoCapture, 0)
            
            if not cap.isOpened():
                self.log("❌ Failed to open camera", "ERROR")
                return
                
            self.log("✅ Camera opened successfully")
            
            while True:
                frame = await asyncio.to_thread(self._get_frame, cap)
                if frame is None:
                    await asyncio.sleep(1.0)
                    continue

                await asyncio.sleep(1.0)  # 1 FPS
                await self.out_queue.put(frame)

        except Exception as e:
            self.log(f"❌ Camera error: {e}", "ERROR")
        finally:
            if 'cap' in locals():
                cap.release()
            self.log("📹 Camera capture stopped")

    def _get_screen(self):
        """Enhanced screen capture"""
        try:
            sct = mss.mss()
            monitor = sct.monitors[0]  # Primary monitor

            screenshot = sct.grab(monitor)
            
            # Convert to PIL Image
            img = PIL.Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            # Resize for efficiency
            img.thumbnail([1024, 1024])

            # Convert to base64
            image_io = io.BytesIO()
            img.save(image_io, format="jpeg")
            image_io.seek(0)

            mime_type = "image/jpeg"
            image_bytes = image_io.read()
            
            self.stats["frames_sent"] += 1
            
            return {
                "mime_type": mime_type, 
                "data": base64.b64encode(image_bytes).decode()
            }
            
        except Exception as e:
            self.log(f"❌ Error capturing screen: {e}", "ERROR")
            return None

    async def get_screen(self):
        """Enhanced screen capture loop"""
        self.log("🖥️ Starting screen capture...")
        
        while True:
            frame = await asyncio.to_thread(self._get_screen)
            if frame is None:
                await asyncio.sleep(1.0)
                continue

            await asyncio.sleep(1.0)  # 1 FPS
            await self.out_queue.put(frame)

    async def send_realtime(self):
        """Send data from queue to Gemini"""
        while True:
            try:
                msg = await self.out_queue.get()
                await self.session.send(input=msg)
                
                if msg.get("mime_type") == "audio/pcm":
                    self.stats["audio_chunks_sent"] += 1
                    
            except Exception as e:
                self.log(f"❌ Error sending data: {e}", "ERROR")

    async def listen_audio(self):
        """Enhanced audio capture with better error handling"""
        try:
            self.log("🎤 Starting audio capture...")
            
            mic_info = pya.get_default_input_device_info()
            self.log(f"🎤 Using microphone: {mic_info['name']}")
            
            self.audio_stream = await asyncio.to_thread(
                pya.open,
                format=FORMAT,
                channels=CHANNELS,
                rate=SEND_SAMPLE_RATE,
                input=True,
                input_device_index=mic_info["index"],
                frames_per_buffer=CHUNK_SIZE,
            )
            
            kwargs = {"exception_on_overflow": False} if __debug__ else {}
            
            while True:
                data = await asyncio.to_thread(
                    self.audio_stream.read, 
                    CHUNK_SIZE, 
                    **kwargs
                )
                await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})
                
        except Exception as e:
            self.log(f"❌ Audio capture error: {e}", "ERROR")

    async def receive_audio(self):
        """Enhanced response handling with text logging"""
        while True:
            try:
                turn = self.session.receive()
                async for response in turn:
                    if response.tool_code:
                        for tool_call in response.tool_code.tool_calls:
                            if tool_call.function_call:
                                function_name = tool_call.function_call.name
                                if function_name in self.function_handler:
                                    result = self.function_handler[function_name]()
                                    await self.session.send(tool_code_output={
                                        "tool_call_id": tool_call.id,
                                        "output": result
                                    })

                    if data := response.data:
                        self.audio_in_queue.put_nowait(data)
                        continue
                        
                    if text := response.text:
                        print(f"\n🤖 Gemini: {text}")
                        self.conversation_log.append({
                            "timestamp": datetime.now().isoformat(),
                            "type": "ai_response",
                            "content": text
                        })

                self.stats["responses_received"] += 1
                
                # Clear audio queue on interruption
                while not self.audio_in_queue.empty():
                    self.audio_in_queue.get_nowait()
                    
            except Exception as e:
                self.log(f"❌ Error receiving response: {e}", "ERROR")

    async def play_audio(self):
        """Enhanced audio playback"""
        try:
            stream = await asyncio.to_thread(
                pya.open,
                format=FORMAT,
                channels=CHANNELS,
                rate=RECEIVE_SAMPLE_RATE,
                output=True,
            )
            
            while True:
                bytestream = await self.audio_in_queue.get()
                await asyncio.to_thread(stream.write, bytestream)
                
        except Exception as e:
            self.log(f"❌ Audio playback error: {e}", "ERROR")

    async def run(self):
        """Enhanced main loop with better error handling"""
        try:
            self.log("🚀 Starting Gemini Live API connection...")
            self.stats["start_time"] = datetime.now()
            
            async with (
                client.aio.live.connect(model=MODEL, config=CONFIG) as session,
                asyncio.TaskGroup() as tg,
            ):
                self.session = session
                self.log("✅ Connected to Gemini Live API!")

                # Initialize queues
                self.audio_in_queue = asyncio.Queue()
                self.out_queue = asyncio.Queue(maxsize=5)

                # Start all tasks
                send_text_task = tg.create_task(self.send_text())
                tg.create_task(self.send_realtime())
                tg.create_task(self.listen_audio())
                
                # Start video capture based on mode
                if self.video_mode == "camera":
                    tg.create_task(self.get_frames())
                elif self.video_mode == "screen":
                    tg.create_task(self.get_screen())

                tg.create_task(self.receive_audio())
                tg.create_task(self.play_audio())

                await send_text_task
                raise asyncio.CancelledError("User requested exit")

        except asyncio.CancelledError:
            self.log("👋 Session ended by user")
        except Exception as e:
            self.log(f"❌ Unexpected error: {e}", "ERROR")
            if self.debug:
                traceback.print_exc()
        finally:
            if self.audio_stream:
                self.audio_stream.close()
            self.log("🧹 Cleanup completed")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        type=str,
        default=DEFAULT_MODE,
        help="pixels to stream from",
        choices=["camera", "screen", "none"],
    )
    args = parser.parse_args()
    main = AudioLoop(video_mode=args.mode)
    asyncio.run(main.run())

if __name__ == "__main__":
    main()