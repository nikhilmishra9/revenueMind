import streamlit as st
from src.services.ai_service import answer_data_question

def render_ai_insight(api_key, analysis_func, key_suffix, *args, **kwargs):
    """
    Reusable component to render AI "Analyze" button and display results.
    Accepts 'header' in kwargs to render inline with the button.
    """
    # Extract header if present, so it's not passed to the analysis function
    header = kwargs.pop('header', None)
    
    # Unique keys for session state
    show_key = f"show_ai_{key_suffix}"
    
    # Layout: Header on left (4 parts), Button on right (2 parts) to fit two buttons
    col1, col2 = st.columns([4, 2], vertical_alignment="center")
    
    with col1:
        if header:
            if header.startswith("#"):
                st.markdown(header)
            else:
                st.subheader(header)

    with col2:
        # AI Buttons: Describe and Ask Data
        b1, b2 = st.columns(2)
        with b1:
            if api_key:
                if st.button(f"✨ Describe", key=f"btn_{key_suffix}", use_container_width=True, help="Generate AI insights"):
                    st.session_state[show_key] = True
            else:
                st.button("✨ Describe", disabled=True, key=f"btn_dis_{key_suffix}", help="Add API Key in sidebar", use_container_width=True)
        
        with b2:
            if st.button("💬 Ask Data", key=f"chat_{key_suffix}", type="secondary", use_container_width=True, help="Chat with your data"):
                st.session_state['chat_dialog_open'] = True
                st.rerun()
            
    if st.session_state.get(show_key, False):
        with st.chat_message("assistant"):
            with st.spinner("Analyzing data..."):
                # Call the passed function with arguments
                summary = analysis_func(*args, api_key=api_key, **kwargs)
                
            if "Error" in summary:
                st.error(summary)
            else:
                st.markdown(f"### 🤖 AI Insight: {key_suffix}")
                st.write(summary)
                if st.button("Close", key=f"close_{key_suffix}"):
                    st.session_state[show_key] = False
                    st.rerun()
        st.markdown("---")

@st.dialog("💬 Ask the Data", width="large")
def show_chat_dialog(df, api_key):
    """Floating chat interface in a dialog"""
    if not api_key:
        st.info("🔑 Please add your Gemini API key in the sidebar (**✨ AI Settings**) to enable the chatbot.")
        return
    
    st.caption("💡 Ask questions in plain English about your sales data")
    st.markdown("---")
    
    # Initialize chat history if needed (though usually handled in main)
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []
    
    # Display chat history
    chat_container = st.container(height=400)
    with chat_container:
        for msg in st.session_state['chat_history']:
            with st.chat_message(msg['role']):
                st.write(msg['content'])
    
    # Chat input at bottom
    if question := st.chat_input("e.g., Which territory had the best growth in Q4?", key="dialog_chat_input"):
        # Add user message to history
        st.session_state['chat_history'].append({
            'role': 'user',
            'content': question
        })
        
        # Generate and display answer
        with st.spinner("🤔 Thinking..."):
            answer = answer_data_question(question, df, api_key)
        
        # Add assistant response to history
        st.session_state['chat_history'].append({
            'role': 'assistant',
            'content': answer
        })
        
        # Keep dialog open and rerun to show the new messages
        st.session_state['chat_dialog_open'] = True
        st.rerun()
    
    # Clear chat and close buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear History", key="clear_chat_dialog", use_container_width=True):
            st.session_state['chat_history'] = []
            st.rerun()
    with col2:
        if st.button("✖️ Close Chat", key="close_chat_dialog", use_container_width=True):
            st.session_state['chat_dialog_open'] = False
            st.rerun()
