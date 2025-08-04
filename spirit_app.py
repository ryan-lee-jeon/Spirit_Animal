import streamlit as st
import openai
from openai import OpenAI
import json
import re

# App configuration
st.set_page_config(
    page_title="🦋 Spirit Animal Discovery",
    page_icon="🦋",
    layout="centered"
)

# Initialize session state
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'question_count' not in st.session_state:
    st.session_state.question_count = 0
if 'spirit_animal' not in st.session_state:
    st.session_state.spirit_animal = None
if 'generated_image' not in st.session_state:
    st.session_state.generated_image = None
if 'conversation_complete' not in st.session_state:
    st.session_state.conversation_complete = False
if 'user_input' not in st.session_state:
    st.session_state.user_input = ""

# App title and intro
st.title("🦋 Discover Your Spirit Animal")
st.write("Have a conversation with our AI guide to discover your spirit animal through personalized questions!")

# Sidebar for API key input
with st.sidebar:
    st.header("🔑 Setup")
    api_key = st.text_input("Enter OpenAI API Key:", type="password", 
                           help="Get your API key from https://platform.openai.com/api-keys")
    
    if api_key:
        st.success("API key provided!")
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
    else:
        st.warning("Please enter your OpenAI API key to continue")
    
    st.markdown("---")
    st.write(f"**Questions Asked:** {st.session_state.question_count}/10")
    
    if st.button("🔄 Start Over"):
        st.session_state.conversation_history = []
        st.session_state.question_count = 0
        st.session_state.spirit_animal = None
        st.session_state.generated_image = None
        st.session_state.conversation_complete = False
        st.session_state.user_input = ""
        st.rerun()

# Function to get next AI question or final analysis
def get_ai_response(conversation_history, client, is_final=False):
    if is_final:
        # Final analysis prompt
        conversation_text = "\n".join([f"AI: {msg['ai']}\nUser: {msg['user']}" for msg in conversation_history])
        
        prompt = f"""Based on this entire conversation about personality and preferences, determine the user's spirit animal and provide a detailed analysis:

Conversation:
{conversation_text}

Please respond in this exact JSON format:
{{
    "animal": "Animal Name",
    "explanation": "3-4 sentence detailed explanation of why this animal perfectly matches their personality based on the conversation",
    "traits": ["trait1", "trait2", "trait3", "trait4"],
    "connection": "2-3 sentences about how they can connect with this spirit animal energy in daily life"
}}

Choose thoughtfully from animals like: Wolf, Eagle, Dolphin, Fox, Bear, Lion, Owl, Butterfly, Horse, Tiger, Turtle, Hummingbird, Elephant, Deer, Whale, Raven, Snake, Rabbit, Leopard, Hawk, Panther, Otter, Falcon, or Swan. Consider their full personality profile."""

    else:
        # Next question prompt
        if not conversation_history:
            conversation_text = "This is the start of the conversation."
        else:
            conversation_text = "\n".join([f"AI: {msg['ai']}\nUser: {msg['user']}" for msg in conversation_history[-3:]])  # Last 3 exchanges for context
        
        prompt = f"""You are a wise, friendly AI guide helping someone discover their spirit animal through conversation. You ask thoughtful, engaging questions about their personality, preferences, and behavior.

Conversation so far:
{conversation_text}

Guidelines:
- Ask ONE engaging, open-ended question that reveals personality
- Make it conversational and warm, not clinical
- Build on previous answers when possible
- Explore different aspects: how they handle stress, their ideal environment, relationships, challenges, dreams, fears, energy levels, decision-making style, etc.
- Keep questions natural and flowing
- Aim for 5-10 total questions before analysis

Respond with just the next question (no JSON, no formatting - just the question as if speaking to a friend)."""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )
        
        result = response.choices[0].message.content.strip()
        
        if is_final:
            # Parse JSON response
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {
                    "animal": "Wolf", 
                    "explanation": "Based on our conversation, you embody the spirit of the wolf - intelligent, loyal, and strong.",
                    "traits": ["Intelligent", "Loyal", "Independent", "Strong"],
                    "connection": "Connect with your wolf energy by trusting your instincts and valuing your pack."
                }
        else:
            return result
            
    except Exception as e:
        st.error(f"Error getting AI response: {str(e)}")
        if is_final:
            return None
        else:
            return "Tell me about a time when you felt most like yourself. What were you doing?"

# Function to generate image using DALL-E
def generate_spirit_animal_image(animal_data, conversation_history, client):
    animal = animal_data['animal']
    traits = ", ".join(animal_data['traits'])
    
    # Create a more detailed prompt based on conversation
    conversation_context = " ".join([msg['user'][:100] for msg in conversation_history[-3:]])  # Recent context
    
    prompt = f"A majestic and mystical {animal} in a beautiful natural setting that reflects their personality. The {animal} embodies {traits}. Digital art style, vibrant colors, ethereal and spiritual atmosphere, detailed and inspiring. The scene should feel personal and meaningful, representing wisdom and connection to nature."
    
    try:
        response = client.images.generate(
            model="dall-e-2",
            prompt=prompt,
            size="512x512",
            n=1,
        )
        
        return response.data[0].url
    except Exception as e:
        st.error(f"Error generating image: {str(e)}")
        return None

# Main app logic
if not api_key:
    st.warning("👆 Please enter your OpenAI API key in the sidebar to begin your spirit animal journey!")
    st.stop()

# Display conversation history
if st.session_state.conversation_history:
    st.subheader("🗣️ Our Conversation")
    for i, exchange in enumerate(st.session_state.conversation_history):
        with st.container():
            st.markdown(f"**🤖 AI Guide:** {exchange['ai']}")
            st.markdown(f"**👤 You:** {exchange['user']}")
            if i < len(st.session_state.conversation_history) - 1:
                st.markdown("---")

# Show results if conversation is complete
if st.session_state.conversation_complete and st.session_state.spirit_animal:
    st.markdown("---")
    st.balloons()
    st.header(f"🦋 Your Spirit Animal: {st.session_state.spirit_animal['animal']}")
    
    # Display explanation
    st.write("### Deep Personality Analysis:")
    st.write(st.session_state.spirit_animal['explanation'])
    
    # Display traits
    st.write("### Your Core Traits:")
    traits_text = " • ".join(st.session_state.spirit_animal['traits'])
    st.write(f"**{traits_text}**")
    
    # Display connection advice
    if 'connection' in st.session_state.spirit_animal:
        st.write("### Connecting with Your Spirit Animal:")
        st.write(st.session_state.spirit_animal['connection'])
    
    # Generate and display image
    if st.session_state.generated_image is None:
        with st.spinner("🎨 Creating your personalized spirit animal artwork based on our conversation..."):
            st.session_state.generated_image = generate_spirit_animal_image(
                st.session_state.spirit_animal, 
                st.session_state.conversation_history, 
                client
            )
    
    if st.session_state.generated_image:
        st.write("### Your Personal Spirit Animal Artwork:")
        st.image(st.session_state.generated_image, 
                caption=f"Your {st.session_state.spirit_animal['animal']} Spirit Animal", 
                use_container_width=True)

# Continue conversation or start new one
elif not st.session_state.conversation_complete:
    # Get next question if we haven't asked too many
    if st.session_state.question_count < 10:
        if not st.session_state.conversation_history:
            # First question
            st.subheader("🤖 AI Guide")
            st.write("Hello! I'm here to help you discover your spirit animal through our conversation. Let's start with something personal...")
            
            with st.spinner("Thinking of the perfect first question..."):
                first_question = get_ai_response([], client)
            
            st.write(f"**{first_question}**")
            
            # User input
            user_response = st.text_area("Your response:", key="current_response", height=100)
            
            if st.button("Continue Conversation"):
                if user_response.strip():
                    st.session_state.conversation_history.append({
                        'ai': first_question,
                        'user': user_response.strip()
                    })
                    st.session_state.question_count += 1
                    st.rerun()
                else:
                    st.warning("Please share your thoughts before continuing!")
        
        else:
            # Get next question based on conversation so far
            st.subheader("🤖 AI Guide")
            
            with st.spinner("Thinking about your response..."):
                next_question = get_ai_response(st.session_state.conversation_history, client)
            
            st.write(f"**{next_question}**")
            
            # User input
            user_response = st.text_area("Your response:", key=f"response_{st.session_state.question_count}", height=100)
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                if st.button("Continue Conversation"):
                    if user_response.strip():
                        st.session_state.conversation_history.append({
                            'ai': next_question,
                            'user': user_response.strip()
                        })
                        st.session_state.question_count += 1
                        st.rerun()
                    else:
                        st.warning("Please share your thoughts before continuing!")
            
            with col2:
                if st.button("I'm Ready for My Spirit Animal!") and st.session_state.question_count >= 3:
                    if user_response.strip():
                        st.session_state.conversation_history.append({
                            'ai': next_question,
                            'user': user_response.strip()
                        })
                    
                    with st.spinner("🔮 Analyzing our conversation to discover your spirit animal..."):
                        st.session_state.spirit_animal = get_ai_response(st.session_state.conversation_history, client, is_final=True)
                        st.session_state.conversation_complete = True
                    st.rerun()
    
    else:
        # Reached max questions, force analysis
        with st.spinner("🔮 We've had a wonderful conversation! Let me analyze everything to discover your spirit animal..."):
            st.session_state.spirit_animal = get_ai_response(st.session_state.conversation_history, client, is_final=True)
            st.session_state.conversation_complete = True
        st.rerun()

# Footer
st.markdown("---")
st.markdown("*Experience a personalized journey to discover the animal spirit that resonates with your unique soul* 🌟")