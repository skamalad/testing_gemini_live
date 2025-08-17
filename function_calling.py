import asyncio
import json
import wave
from google import genai
from google.genai import types


class VoiceAssistant:
    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-2.0-flash-live-001"

        # Define your smart home functions
        self.function_declarations = [
            {
                "name": "control_lights",
                "description": "Control smart lights in the house",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "room": {
                            "type": "string",
                            "description": "Room where lights are located (living_room, bedroom, kitchen)"
                        },
                        "action": {
                            "type": "string",
                            "description": "Action to perform (on, off, dim)",
                            "enum": ["on", "off", "dim"]
                        },
                        "brightness": {
                            "type": "integer",
                            "description": "Brightness level 0-100 (only for dim action)",
                            "minimum": 0,
                            "maximum": 100
                        }
                    },
                    "required": ["room", "action"]
                }
            },
            {
                "name": "get_weather",
                "description": "Get current weather information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "City or location to get weather for"
                        }
                    },
                    "required": ["location"]
                }
            },
            {
                "name": "set_thermostat",
                "description": "Control the smart thermostat",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "temperature": {
                            "type": "integer",
                            "description": "Target temperature in Fahrenheit"
                        },
                        "mode": {
                            "type": "string",
                            "description": "Thermostat mode",
                            "enum": ["heat", "cool", "auto", "off"]
                        }
                    },
                    "required": ["temperature"]
                }
            }
        ]

        # Session configuration
        self.config = {
            "response_modalities": ["AUDIO", "TEXT"],
            "system_instruction": {
                "parts": [{
                    "text": """You are a helpful voice assistant for smart home control. 
                    You can control lights, get weather, and adjust the thermostat. 
                    Respond naturally and conversationally. When performing actions,
                    confirm what you've done in a friendly way."""
                }]
            },
            "tools": [{"function_declarations": self.function_declarations}],
            "speech_config": {
                "voice_config": {
                    "prebuilt_voice_config": {
                        "voice_name": "Kore"  # Natural-sounding voice
                    }
                }
            }
        }

    async def control_lights(self, room, action, brightness=None):
        """Simulate controlling smart lights"""
        print(f"🔆 Controlling lights: {room} - {action}")
        if action == "dim" and brightness:
            return f"Dimmed {room} lights to {brightness}%"
        elif action == "on":
            return f"Turned on {room} lights"
        elif action == "off":
            return f"Turned off {room} lights"
        return f"Light action completed in {room}"

    async def get_weather(self, location):
        """Simulate getting weather data"""
        print(f"🌤️ Getting weather for: {location}")
        # In real implementation, call weather API
        return f"The weather in {location} is sunny, 72°F with light winds"

    async def set_thermostat(self, temperature, mode="auto"):
        """Simulate controlling thermostat"""
        print(f"🌡️ Setting thermostat: {temperature}°F, mode: {mode}")
        return f"Set thermostat to {temperature}°F in {mode} mode"

    async def execute_function(self, function_call):
        """Execute the requested function and return result"""
        function_name = function_call.name
        args = function_call.args

        try:
            if function_name == "control_lights":
                result = await self.control_lights(**args)
            elif function_name == "get_weather":
                result = await self.get_weather(**args)
            elif function_name == "set_thermostat":
                result = await self.set_thermostat(**args)
            else:
                result = f"Unknown function: {function_name}"

            return types.FunctionResponse(
                id=function_call.id,
                name=function_name,
                response={"result": result}
            )
        except Exception as e:
            return types.FunctionResponse(
                id=function_call.id,
                name=function_name,
                response={"error": str(e)}
            )

    async def run_voice_session(self):
        """Main voice assistant session"""
        print("🎤 Voice Assistant Started! Say something...")
        print("Commands you can try:")
        print("- 'Turn on the living room lights'")
        print("- 'What's the weather in San Francisco?'")
        print("- 'Set the temperature to 72 degrees'")
        print("- 'Dim the bedroom lights to 30%'")
        print("\nType 'exit' to quit\n")

        async with self.client.aio.live.connect(
                model=self.model,
                config=self.config
        ) as session:

            # Handle text input for demo (in real app, this would be audio)
            while True:
                try:
                    # Get user input (simulating voice input)
                    user_input = input("You: ")
                    if user_input.lower() == 'exit':
                        break

                    # Send user message
                    await session.send_client_content(
                        turns={"role": "user", "parts": [{"text": user_input}]},
                        turn_complete=True
                    )

                    print("Assistant: ", end="", flush=True)

                    # Process responses
                    async for response in session.receive():
                        if response.server_content:
                            # Handle text response
                            if response.text:
                                print(response.text, end="", flush=True)

                            # Handle function calls
                            if hasattr(response, 'tool_call') and response.tool_call:
                                function_responses = []
                                for function_call in response.tool_call.function_calls:
                                    print(f"\n🔧 Executing: {function_call.name}")
                                    func_response = await self.execute_function(function_call)
                                    function_responses.append(func_response)

                                # Send function results back
                                await session.send_tool_response(
                                    function_responses=function_responses
                                )

                            # Check if turn is complete
                            if response.server_content.turn_complete:
                                print("\n")
                                break

                except KeyboardInterrupt:
                    print("\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"Error: {e}")

    async def run_audio_session(self, audio_file_path=None):
        """Handle real audio input/output"""
        print("🎤 Audio Voice Assistant Started!")

        async with self.client.aio.live.connect(
                model=self.model,
                config=self.config
        ) as session:

            # If audio file provided, send it
            if audio_file_path:
                print(f"📼 Processing audio file: {audio_file_path}")
                with open(audio_file_path, 'rb') as audio_file:
                    audio_data = audio_file.read()
                    await session.send_realtime_input(
                        audio=types.Blob(
                            data=audio_data,
                            mime_type="audio/pcm;rate=16000"
                        )
                    )

            # Setup audio output file
            output_file = wave.open("assistant_response.wav", "wb")
            output_file.setnchannels(1)
            output_file.setsampwidth(2)
            output_file.setframerate(24000)

            print("🔊 Processing and generating audio response...")

            async for response in session.receive():
                # Save audio response
                if response.data:
                    output_file.writeframes(response.data)

                # Handle function calls in audio mode
                if hasattr(response, 'tool_call') and response.tool_call:
                    function_responses = []
                    for function_call in response.tool_call.function_calls:
                        print(f"🔧 Executing: {function_call.name}")
                        func_response = await self.execute_function(function_call)
                        function_responses.append(func_response)

                    await session.send_tool_response(
                        function_responses=function_responses
                    )

                # Check if response is complete
                if response.server_content and response.server_content.turn_complete:
                    break

            output_file.close()
            print("✅ Audio response saved to 'assistant_response.wav'")


# Usage example
async def main():
    # Initialize with your Gemini API key
    assistant = VoiceAssistant(api_key="YOUR_GEMINI_API_KEY")

    # Run text-based session (for demo)
    await assistant.run_voice_session()

    # Uncomment to test with audio file:
    # await assistant.run_audio_session("path/to/your/audio.pcm")


if __name__ == "__main__":
    asyncio.run(main())