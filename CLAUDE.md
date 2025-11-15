# CLAUDE.md - AI Assistant Guide

## Project Overview

This is a **Gemini Live API Testing Suite** - a comprehensive collection of demos, tools, and experiments for Google's Gemini Live API. The project showcases real-time audio/video interaction, function calling, and advanced conversation management capabilities.

### Purpose
- Test and demonstrate various features of Google's Gemini Live API
- Provide reference implementations for real-time voice assistants
- Showcase multimodal AI interactions (audio, video, text)
- Demonstrate production-ready voice assistant patterns with smart home integration
- Explore advanced features like context optimization and instruction management

### Target Use Cases
- Real-time voice assistants with audio/video processing
- Smart home control via natural language
- Customer service automation (specifically for travel/booking systems)
- Multimodal AI interactions with camera/screen sharing
- Production voice AI applications with proper session management

---

## Repository Structure

```
testing_gemini_live/
├── Core Demos (Live API implementations)
│   ├── gemini_live_01.py              # Basic audio file I/O demo
│   ├── gemini_live_02.py              # Simple text-based session
│   ├── gemini_live_tool_call.py       # Full-featured multimodal demo ⭐
│   └── live_simple_cli.py             # Official DeepMind CLI reference
│
├── Production Examples
│   ├── function_calling.py            # Smart home voice assistant ⭐
│   ├── adk_audio_to_audio.py          # ADK-based customer service ⭐
│   └── name_correction.py             # Booking management utilities
│
├── Advanced Features
│   └── instruction_optimization.py    # Context management system ⭐
│
├── Web Interface
│   ├── index.tsx                      # TypeScript/Lit web component
│   └── simple_websocket_server.py     # WebSocket server
│
├── Testing & Setup
│   ├── test_minimal.py                # API connection testing
│   ├── setup.py                       # Automated setup script
│   └── demo.py                        # Quick demo script
│
├── Configuration
│   ├── requirements.txt               # Python dependencies
│   ├── .env                          # API keys (not in git)
│   └── env.txt                       # Environment reference
│
└── Assets
    ├── audio.wav                      # Sample output
    └── sample.wav                     # Sample input
```

**⭐ = Most important files for understanding the architecture**

---

## Key Technologies & Dependencies

### Core Dependencies
- **google-genai** (v1.5.0) - Google's Generative AI SDK for Gemini
- **google-adk** - Audio Development Kit for production voice apps
- **pyaudio** - Real-time audio I/O
- **opencv-python (cv2)** - Camera capture and image processing
- **PIL/pillow** - Image manipulation
- **mss** - Screen capture
- **websockets** - WebSocket communication
- **asyncio** - Asynchronous programming

### Python Version
- Python 3.8+

### API Models Used
- `gemini-2.0-flash-exp` - Latest experimental model
- `gemini-2.5-flash-preview-native-audio-dialog` - Native audio dialog (primary)
- `gemini-2.0-flash-live-001` - Live streaming model
- `gemini-1.5-flash` / `gemini-1.5-pro` - Fallback models

---

## Architecture & Code Patterns

### 1. Audio Configuration Standards

**Consistent across all files:**
```python
# Input Audio (User → Gemini)
FORMAT = pyaudio.paInt16
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
CHUNK_SIZE = 1024  # or 512 for ADK

# Output Audio (Gemini → User)
RECEIVE_SAMPLE_RATE = 24000
```

### 2. Common Async Pattern

All major implementations use **async/await** with **asyncio.TaskGroup**:

```python
async def run(self):
    async with (
        client.aio.live.connect(model=MODEL, config=CONFIG) as session,
        asyncio.TaskGroup() as tg,
    ):
        # Create queues
        self.audio_in_queue = asyncio.Queue()
        self.out_queue = asyncio.Queue(maxsize=5)

        # Launch concurrent tasks
        tg.create_task(self.send_text())
        tg.create_task(self.send_realtime())
        tg.create_task(self.listen_audio())
        tg.create_task(self.receive_audio())
        tg.create_task(self.play_audio())
```

**Key Pattern:** Multiple concurrent tasks managed by TaskGroup for:
- Audio input capture
- Audio output playback
- Text input handling
- Response receiving
- Video/screen capture (optional)

### 3. Session Configuration Pattern

```python
CONFIG = types.LiveConnectConfig(
    response_modalities=["AUDIO", "TEXT"],
    media_resolution="MEDIA_RESOLUTION_MEDIUM",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Zephyr"  # or "Kore"
            )
        )
    ),
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=25600,
        sliding_window=types.SlidingWindow(target_tokens=12800),
    ),
    tools=tools,  # Optional function calling tools
)
```

### 4. Function Calling Pattern

**Two approaches found in codebase:**

#### Approach A: Manual Tool Handling (gemini_live_tool_call.py)
```python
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

# In receive loop:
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
```

#### Approach B: ADK-Based (adk_audio_to_audio.py)
```python
# Define tool as Python function with docstring
def order_status_tool(order_id: str):
    """Get the current status and details of an order.

    Args:
        order_id: The order ID to look up.

    Returns:
        Dictionary containing order status details
    """
    return get_order_status(order_id)

# Register with ADK Agent
agent = Agent(
    name="customer_service_agent",
    model=MODEL,
    instruction="...",
    tools=[order_status_tool, name_change_tool],
)
```

### 5. Context Optimization Pattern (instruction_optimization.py)

**Key Innovation:** Dynamic prompt assembly based on conversation phase

```python
class ConversationPhase(Enum):
    GREETING = "greeting"
    IDENTITY_VERIFICATION = "identity_verification"
    ISSUE_IDENTIFICATION = "issue_identification"
    TOOL_EXECUTION = "tool_execution"
    RESOLUTION = "resolution"
    CLOSING = "closing"

@dataclass
class SessionMetadata:
    user_id: str
    session_id: str
    current_phase: ConversationPhase
    # ... other fields for efficient context management
```

**Purpose:** Reduce token usage by only including relevant instructions for current conversation phase.

---

## Development Workflows

### Initial Setup

```bash
# Option 1: Automated setup
python setup.py

# Option 2: Manual setup
pip install -r requirements.txt

# Configure API key
echo "GEMINI_API_KEY=your_key_here" > .env
```

### Running Demos

```bash
# Basic audio processing
python gemini_live_01.py

# Text-based session
python gemini_live_02.py

# Full multimodal demo with camera
python gemini_live_tool_call.py --mode camera

# Full multimodal demo with screen capture
python gemini_live_tool_call.py --mode screen

# Smart home voice assistant
python function_calling.py

# ADK-based customer service
python adk_audio_to_audio.py

# API connection testing
python test_minimal.py
```

### Common Commands in Interactive Sessions

When running `gemini_live_tool_call.py`:
- `help` - Show available commands
- `stats` - Display session statistics
- `save [filename]` - Save conversation log
- `clear` - Clear screen
- `q` or `quit` - Exit

---

## Code Conventions & Best Practices

### 1. Error Handling

All implementations follow robust error handling:

```python
try:
    # Main logic
    async with session:
        # ... operations
except asyncio.CancelledError:
    self.log("👋 Session ended by user")
except Exception as e:
    self.log(f"❌ Unexpected error: {e}", "ERROR")
    if self.debug:
        traceback.print_exc()
finally:
    # Cleanup
    if self.audio_stream:
        self.audio_stream.close()
    self.log("🧹 Cleanup completed")
```

### 2. Logging Pattern

Enhanced logging with timestamps and emoji indicators:

```python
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
```

**Emoji conventions:**
- 🚀 - Starting/initialization
- ✅ - Success
- ❌ - Error
- ⚠️ - Warning
- 📹 - Camera/video
- 🎤 - Microphone/audio input
- 🔊 - Audio output
- 💬 - Text/messages
- 🤖 - AI response
- 📊 - Statistics
- 🔧 - Function/tool execution

### 3. Image/Video Processing

**Standard pattern for frame capture:**

```python
def _get_frame(self, cap):
    ret, frame = cap.read()
    if not ret:
        return None

    # Convert BGR to RGB for proper color display
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = PIL.Image.fromarray(frame_rgb)
    img.thumbnail([1024, 1024])  # Resize for efficiency

    # Convert to base64
    image_io = io.BytesIO()
    img.save(image_io, format="jpeg")
    image_io.seek(0)

    return {
        "mime_type": "image/jpeg",
        "data": base64.b64encode(image_io.read()).decode()
    }
```

**Important:** Always use 1 FPS for video/screen capture to avoid overwhelming the API.

### 4. Environment Variables

**Always use python-dotenv:**

```python
from dotenv import load_dotenv
load_dotenv()

client = genai.Client(
    http_options={"api_version": "v1beta"},
    api_key=os.environ.get("GEMINI_API_KEY"),
)
```

### 5. Async Threading for Blocking Operations

**Pattern for PyAudio operations:**

```python
# Reading audio (blocking operation)
data = await asyncio.to_thread(
    self.audio_stream.read,
    CHUNK_SIZE,
    exception_on_overflow=False
)

# Writing audio
await asyncio.to_thread(stream.write, bytestream)

# Opening streams
self.audio_stream = await asyncio.to_thread(
    pya.open,
    format=FORMAT,
    channels=CHANNELS,
    rate=SEND_SAMPLE_RATE,
    input=True,
    frames_per_buffer=CHUNK_SIZE,
)
```

---

## Important Implementation Details

### Audio Feedback Prevention

**Problem:** Microphone picks up speaker output causing echo/feedback

**Solutions implemented:**
1. Use headphones (recommended in README)
2. ADK implementation uses audio queue management with interruption detection:

```python
def interrupt(self):
    """Handle interruption by stopping playback and clearing queue"""
    self.audio_queue.clear()
    self.is_playing = False

    if self.playback_task and not self.playback_task.done():
        self.playback_task.cancel()
```

### Interruption Handling

**ADK Pattern (adk_audio_to_audio.py):**

```python
# Check for interruption
if event.actions.state_delta.get("interrupted", False):
    print("🤐 INTERRUPTION DETECTED")
    audio_manager.interrupt()
```

### Session Statistics Tracking

**Pattern from gemini_live_tool_call.py:**

```python
self.stats = {
    "frames_sent": 0,
    "audio_chunks_sent": 0,
    "messages_sent": 0,
    "responses_received": 0,
    "start_time": None
}
```

Update counters throughout execution and provide stats command.

---

## System Instructions & Persona Design

### Customer Service Pattern (adk_audio_to_audio.py)

The codebase includes a production-ready example of a **customer service voice agent** with:

**Key Characteristics:**
- Named persona (Myra)
- Specific accent/language behavior (Indian English, Hinglish)
- Multi-language support with automatic switching
- Gender-appropriate language forms
- Structured conversation flow (greeting → verification → issue → resolution → closing)
- Domain-specific restrictions (post-booking travel queries only)

**Important Instructions:**
- Fast speech but slow for numbers
- Use last 5 digits of IDs only
- Empathetic, human-like responses
- Natural pauses and varied pitch
- Interrupt-aware (listen before responding)

**Reference:** See lines 201-274 in `adk_audio_to_audio.py` for complete system instruction template.

---

## Testing & Validation

### API Connection Testing

Use `test_minimal.py` to validate:
- Multiple Gemini model compatibility
- API key validation
- Connection stability
- Error handling

### Manual Testing Checklist

When modifying code:
1. Test API key loading from `.env`
2. Verify audio devices (microphone/speakers)
3. Test interruption handling
4. Verify function calling with sample inputs
5. Check error handling for network issues
6. Test cleanup on exit (audio streams, sessions)

---

## Common Pitfalls & Solutions

### 1. Audio Device Issues

**Problem:** `OSError: [Errno -9999] Unanticipated host error`

**Solutions:**
```python
# Get default device info first
mic_info = pya.get_default_input_device_info()
print(f"Using microphone: {mic_info['name']}")

# Use explicit device index
self.audio_stream = await asyncio.to_thread(
    pya.open,
    input_device_index=mic_info["index"],
    exception_on_overflow=False  # Prevent overflow errors
)
```

### 2. Queue Overflow

**Problem:** Audio queue grows unbounded

**Solution:**
```python
# Set maxsize for output queue
self.out_queue = asyncio.Queue(maxsize=5)

# Clear on interruption
while not self.audio_in_queue.empty():
    self.audio_in_queue.get_nowait()
```

### 3. Function Calling Not Working

**Check:**
1. Tools properly registered in CONFIG
2. Response modalities include "TEXT" for function responses
3. Function handler dictionary includes function name
4. Tool call ID properly returned in response

### 4. Video/Camera Not Working

**macOS:** Grant permissions in System Preferences → Security & Privacy → Camera/Screen Recording

**Code:**
```python
# Always check if camera opened
cap = await asyncio.to_thread(cv2.VideoCapture, 0)
if not cap.isOpened():
    self.log("❌ Failed to open camera", "ERROR")
    return
```

---

## Environment Configuration

### Required Environment Variables

```bash
# .env file
GEMINI_API_KEY=your_api_key_here
```

### Optional Variables (for Vertex AI setup)

```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

**Note:** Most examples use Google AI Studio API (simpler), not Vertex AI.

---

## Git Conventions

### .gitignore Coverage

The project properly ignores:
- `.env` and `.env.local` (API keys)
- `__pycache__/` and `*.pyc` (Python bytecode)
- Virtual environments (`venv/`, `env/`)
- IDE files (`.vscode/`, `.idea/`)
- OS files (`.DS_Store`, `Thumbs.db`)

### File Organization

- Demo scripts in root directory
- No subdirectories (flat structure)
- Clear naming: `<feature>_<type>.py` (e.g., `gemini_live_tool_call.py`)

---

## When Working with This Codebase

### As an AI Assistant, You Should:

1. **Preserve Audio Configurations**
   - Don't modify sample rates without good reason
   - Keep chunk sizes consistent with existing patterns

2. **Follow Async Patterns**
   - Use `asyncio.to_thread()` for blocking PyAudio calls
   - Use TaskGroup for managing concurrent tasks
   - Always include proper cleanup in finally blocks

3. **Maintain Error Handling**
   - Keep try/except/finally structure
   - Log errors with appropriate emoji/level
   - Never swallow exceptions silently

4. **Respect API Limits**
   - 1 FPS for video/screen capture
   - Queue maxsize to prevent memory issues
   - Context window compression for long conversations

5. **Test API Keys Safely**
   - Never hardcode API keys
   - Always use environment variables
   - Verify `.env` is in `.gitignore`

6. **Document Complex Logic**
   - Add docstrings for new functions
   - Explain non-obvious async patterns
   - Comment business logic (especially for voice agent instructions)

### Code Modification Guidelines

**When adding features:**
- Follow existing patterns (async, logging, error handling)
- Add to conversation log if implementing session tracking
- Update stats tracking if adding new operations
- Test with both text and audio input modes

**When fixing bugs:**
- Check all similar implementations (may exist in multiple files)
- Verify fix works with both manual and ADK-based approaches
- Test cleanup/interruption scenarios

**When refactoring:**
- Keep backward compatibility with existing demos
- Don't break audio configuration standards
- Preserve logging/debugging capabilities

---

## Key Differences Between Implementations

### gemini_live_tool_call.py vs adk_audio_to_audio.py

| Feature | gemini_live_tool_call.py | adk_audio_to_audio.py |
|---------|-------------------------|----------------------|
| **API** | Direct Google GenAI SDK | Google ADK (Audio Development Kit) |
| **Use Case** | General demo/testing | Production customer service |
| **Tool Handling** | Manual via function_handler dict | Automatic via ADK Agent |
| **Session Management** | Basic (queues + TaskGroup) | Advanced (InMemorySessionService) |
| **Interruption** | Manual queue clearing | Built-in ADK handling |
| **Complexity** | Medium (DIY approach) | High (framework-based) |
| **Best For** | Learning, quick demos | Production deployments |

**Recommendation:** Use `gemini_live_tool_call.py` as reference for understanding core concepts, but use ADK pattern (`adk_audio_to_audio.py`) for production applications.

---

## Quick Reference: File-Specific Notes

### gemini_live_01.py
- Simplest example: file input → Gemini → file output
- Good starting point for understanding basics
- No real-time interaction

### gemini_live_02.py
- Text-only session (no audio I/O)
- Demonstrates session lifecycle
- Minimal example for testing API connectivity

### gemini_live_tool_call.py ⭐
- **Most comprehensive demo**
- Shows camera, screen, audio, text all together
- Includes stats tracking, conversation logging, help commands
- **Reference this for full-featured implementations**

### function_calling.py
- Clean example of function calling pattern
- Smart home use case (lights, weather, thermostat)
- Shows both text and audio session handling
- Good reference for tool definition syntax

### adk_audio_to_audio.py ⭐
- **Production-grade implementation**
- Shows ADK patterns (Agent, Runner, Session)
- Real customer service scenario (MakeMyTrip)
- Demonstrates proper interruption handling
- **Reference this for production voice apps**

### instruction_optimization.py ⭐
- Advanced: context management strategy
- Shows how to build dynamic prompts
- Phase-based instruction loading
- **Reference this for complex conversational flows**

### name_correction.py
- Utility module showing mock business logic
- Demonstrates tool/agent pattern
- Used by ADK example
- Shows proper function documentation for AI tools

### index.tsx
- Web-based implementation (TypeScript/Lit)
- Browser audio handling with WebRTC
- Different architecture (event-driven)
- Reference for web integrations

---

## Dependencies Quick Reference

### Critical for Core Functionality
```
google-genai==1.5.0          # Primary API
pyaudio                      # Audio I/O
opencv-python                # Camera
pillow                       # Image processing
python-dotenv                # Environment variables
```

### For ADK Features
```
google-adk                   # Audio Development Kit
google-generativeai          # Alternative SDK
```

### For Web Features
```
websockets                   # WebSocket server
```

### For Advanced Features
```
streamlit                    # UI framework (if building dashboards)
inquirerpy                   # CLI prompts
```

---

## Version Compatibility

**Tested with:**
- Python 3.8+
- google-genai 1.5.0
- google-generativeai 0.8.4
- PyAudio (various versions, platform-dependent)

**Platform Notes:**
- **macOS:** May require PortAudio installation (`brew install portaudio`)
- **Linux:** May require `python3-pyaudio` package
- **Windows:** PyAudio installation can be tricky, use pipwin or prebuilt wheels

---

## Security Considerations

### API Key Protection
1. **Never commit `.env` file** (already in .gitignore)
2. **Use environment variables** in production
3. **Rotate keys** if accidentally exposed
4. **Use separate keys** for dev/staging/prod

### Audio Privacy
- **Microphone access** - Users must grant permissions
- **Audio data** - Sent to Google's servers
- **Recordings** - Some examples save audio files locally
- **Screen capture** - Be aware of sensitive information

### Function Calling Security
- **Validate parameters** - Check types, ranges, formats
- **Limit capabilities** - Don't give AI dangerous permissions
- **Mock functions** - Current examples use mock data (safe for testing)
- **Production** - Implement proper authorization for real integrations

---

## Performance Optimization Tips

### Audio Processing
- Use appropriate chunk sizes (512-1024)
- Implement buffering for smooth playback
- Clear queues on interruption

### Video Processing
- Limit to 1 FPS (already implemented)
- Resize images to max 1024x1024
- Use JPEG compression

### Context Management
- Use context window compression (already configured)
- Implement phase-based instruction loading (see instruction_optimization.py)
- Limit conversation history sent to API

### Network
- Handle connection drops gracefully
- Implement retry logic for transient failures
- Monitor API usage/quotas

---

## Troubleshooting Commands

```bash
# Check Python version
python --version

# Verify dependencies
pip list | grep google
pip list | grep pyaudio

# Test audio devices
python -c "import pyaudio; p = pyaudio.PyAudio(); print(p.get_default_input_device_info())"

# Check environment
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Key loaded' if os.getenv('GEMINI_API_KEY') else 'No key')"

# List available audio devices
python -c "import pyaudio; p = pyaudio.PyAudio(); [print(f'{i}: {p.get_device_info_by_index(i)[\"name\"]}') for i in range(p.get_device_count())]"
```

---

## Resources & Documentation

### Official Documentation
- [Google AI Studio](https://ai.google.dev/) - Get API key
- [Gemini Live API Docs](https://ai.google.dev/api/live) - Official documentation
- [Google ADK Docs](https://developers.google.com/adk) - Audio Development Kit

### Related Projects
- WebRTC for browser audio
- PyAudio for Python audio I/O
- OpenCV for image processing

---

## Final Notes for AI Assistants

When working with this codebase:

1. **Read the README.md first** - it contains user-facing documentation
2. **Check existing patterns** before introducing new ones
3. **Test with real audio** - text-only testing misses important issues
4. **Consider latency** - real-time audio is sensitive to delays
5. **Handle interruptions** - users will interrupt the AI mid-speech
6. **Log extensively** - helps debugging async/audio issues
7. **Fail gracefully** - audio issues are common, handle them well
8. **Document changes** - especially for async code and audio configs

**Most Important:** This is a **testing/demo repository**, not production code. Prioritize clarity and educational value over extreme optimization. Each file should be a self-contained example that can be understood independently.

---

**Last Updated:** 2025-11-15
**Codebase Version:** Based on git commits up to a26d820
