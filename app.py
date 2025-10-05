import streamlit as st 
from langgraph_bot import chatbot
from langchain_core.messages import HumanMessage
import tiktoken

def count_tokens(text):
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

st.set_page_config(page_title="TORQUE AI", layout="wide")

st.markdown("""
    <style>
    .stApp {
        background-color: #1a1a1a;
    }
    .sidebar .sidebar-content {
        background-color: #e8f4f8;
    }
    .stChatMessage {
        background-color: #2d2d2d;
        border-radius: 10px;
        padding: 15px;
    }
    .stTextInput > div > div > input {
        background-color: #f0f0f0;
        color: #000000;
    }
    .stTextArea > div > div > textarea {
        background-color: #f0f0f0;
        color: #000000;
    }
    </style>
    """, unsafe_allow_html=True)

if 'current_thread' not in st.session_state:
    st.session_state['current_thread'] = 'General Chat'

if 'threads' not in st.session_state:
    st.session_state['threads'] = {
        'General Chat': {
            'name': 'General Chat',
            'description': 'Default conversation',
            'tokens': 0
        }
    }

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = {}

if 'show_new_thread_form' not in st.session_state:
    st.session_state['show_new_thread_form'] = False

with st.sidebar:
    st.markdown("<h2 style='color: #1e88e5;'> TORQUE AI</h2>", unsafe_allow_html=True)
    
    if st.button('➕ New Conversation', use_container_width=True, type='primary'):
        st.session_state['show_new_thread_form'] = not st.session_state['show_new_thread_form']
    
    if st.session_state['show_new_thread_form']:
        st.markdown("### Create New Thread")
        thread_name = st.text_input('Thread Name', key='thread_name_input')
        thread_description = st.text_area('Description', height=80, key='thread_desc_input')
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button('Create', use_container_width=True, type='primary'):
                if thread_name:
                    if thread_name not in st.session_state['threads']:
                        st.session_state['threads'][thread_name] = {
                            'name': thread_name,
                            'description': thread_description,
                            'tokens': 0
                        }
                        st.session_state['current_thread'] = thread_name
                        st.session_state['show_new_thread_form'] = False
                        st.rerun()
                    else:
                        st.error('Thread name already exists')
                else:
                    st.error('Please enter a thread name')
        with col2:
            if st.button('Cancel', use_container_width=True):
                st.session_state['show_new_thread_form'] = False
                st.rerun()
    
    st.markdown("---")
    st.markdown("<h3 style='color: #1e88e5;'>Active Threads</h3>", unsafe_allow_html=True)
    
    for thread_id, thread_data in st.session_state['threads'].items():
        col1, col2 = st.columns([3, 1])
        
        with col1:
            if st.button(f" {thread_data['name']}", key=f"btn_{thread_id}", use_container_width=True):
                st.session_state['current_thread'] = thread_id
                st.rerun()
        
        with col2:
            st.markdown(f"<small style='color: #666;'>{thread_data['tokens']}</small>", unsafe_allow_html=True)
        
        if thread_data['description']:
            st.markdown(f"<small style='color: #888;'>{thread_data['description'][:50]}...</small>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)

current_thread = st.session_state['current_thread']
current_thread_data = st.session_state['threads'][current_thread]

st.markdown(f"<h1 style='color: #ffffff;'>{current_thread_data['name']}</h1>", unsafe_allow_html=True)
if current_thread_data['description']:
    st.markdown(f"<p style='color: #b0b0b0;'>{current_thread_data['description']}</p>", unsafe_allow_html=True)

st.markdown(f"<p style='color: #888888;'>Total Tokens: {current_thread_data['tokens']}</p>", unsafe_allow_html=True)
st.markdown("---")

if current_thread not in st.session_state['message_history']:
    st.session_state['message_history'][current_thread] = []

for message in st.session_state['message_history'][current_thread]:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

user_input = st.chat_input('How can I help you!')

if user_input:
    st.session_state['message_history'][current_thread].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    config = {"configurable": {"thread_id": current_thread}}
    response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=config)
    ai_msg = response['messages'][-1].content

    st.session_state['message_history'][current_thread].append({'role': 'assistant', 'content': ai_msg})
    with st.chat_message('assistant'):
        st.markdown(ai_msg)
    
    user_tokens = count_tokens(user_input)
    ai_tokens = count_tokens(ai_msg)
    st.session_state['threads'][current_thread]['tokens'] += (user_tokens + ai_tokens)
    
    st.rerun()