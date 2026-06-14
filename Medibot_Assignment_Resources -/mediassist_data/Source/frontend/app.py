import requests
import streamlit as st

API_URL = "http://localhost:8000"

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="MediBot Enterprise Assistant",
    page_icon="🏥",
    layout="wide"
)

# =====================================
# SESSION STATE
# =====================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = ""

if "username" not in st.session_state:
    st.session_state.username = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

# =====================================
# LOGIN PAGE
# =====================================

if not st.session_state.logged_in:

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        st.title("🏥 MediBot")
        st.subheader("Enterprise Healthcare RAG Assistant")

        st.markdown("---")

        username = st.text_input(
            "Username"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button(
            "Login",
            use_container_width=True
        ):

            try:

                response = requests.post(
                    f"{API_URL}/login",
                    json={
                        "username": username,
                        "password": password
                    }
                )

                if response.status_code == 200:

                    data = response.json()

                    st.session_state.logged_in = True
                    st.session_state.role = data["role"]
                    st.session_state.username = data["username"]

                    st.rerun()

                else:

                    st.error(
                        "Invalid username/password"
                    )

            except Exception as e:

                st.error(
                    f"Backend connection failed: {e}"
                )

        st.markdown("---")

        st.info(
            """
            Demo Users

            Doctor:
            dr.mehta / doctor123

            Nurse:
            nurse.priya / nurse123

            Billing:
            billing.ravi / billing123

            Technician:
            tech.anand / tech123

            Admin:
            admin.sys / admin123
            """
        )

# =====================================
# CHAT PAGE
# =====================================

else:

    role = st.session_state.role

    # =================================
    # SIDEBAR
    # =================================

    with st.sidebar:

        st.title("🏥 MediBot")

        st.success(
            f"👤 {st.session_state.username}"
        )

        st.info(
            f"🔐 Role: {role}"
        )

        st.markdown("---")

        # Collections

        try:

            collections_response = requests.get(
                f"{API_URL}/collections/{role}"
            )

            collections = (
                collections_response.json()
                .get("collections", [])
            )

            st.subheader(
                "Accessible Collections"
            )

            for collection in collections:

                st.write(
                    f"✅ {collection}"
                )

        except:

            st.error(
                "Unable to load collections"
            )

        st.markdown("---")

        # System Status

        st.subheader(
            "System Status"
        )

        status = {} # Fallback safe declaration
        try:

            status = requests.get(
                f"{API_URL}/system-status"
            ).json()

            st.write(
                f"Qdrant: {'✅' if status.get('qdrant') else '❌'}"
            )

            st.write(
                f"Database: {'✅' if status.get('database') else '❌'}"
            )

            st.write(
                f"VectorStore: {'✅' if status.get('vectorstore') else '❌'}"
            )

            st.write(
                f"LLM: {'✅' if status.get('llm') else '❌'}"
            )

        except:

            st.warning(
                "System status unavailable"
            )

        st.markdown("---")

        # Vector Store Status

        st.subheader(
            "Vector Store"
        )

        vectorstore_ready = status.get(
            "vectorstore_ready",
            False
        )

        if vectorstore_ready:

            st.success(
                "✅ Vector Store Ready"
            )

        else:

            st.warning(
                "⚠️ Vector Store Missing"
            )

        if st.button(
            "⚙️ Build Vector Store",
            disabled=vectorstore_ready,
            use_container_width=True
        ):

            try:

                response = requests.post(
                    f"{API_URL}/build-vectorstore"
                )

                st.success(
                    response.json().get(
                        "status",
                        "Build started"
                    )
                )

                st.rerun()

            except Exception as e:

                st.error(
                    str(e)
                )

        # =================================
        # LOGOUT
        # =================================
        st.markdown("---")
        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):
            st.session_state.logged_in = False
            st.session_state.role = ""
            st.session_state.username = ""
            st.session_state.messages = [] 
            st.rerun()

    # =================================
    # MAIN PAGE
    # =================================

    st.title(
        "🏥 MediBot Enterprise Assistant"
    )

    st.caption(
        "Hybrid RAG • SQL RAG • RBAC"
    )

    # =================================
    # SUGGESTED QUESTIONS
    # =================================

    st.subheader(
        "Suggested Questions"
    )

    col1, col2 = st.columns(2)

    suggested_question = ""

    with col1:

        if st.button(
            "📄 What is the social media policy?"
        ):

            suggested_question = (
                "What is the social media policy?"
            )

    with col2:

        if st.button(
            "📊 How many claims are pending?"
        ):

            suggested_question = (
                "How many claims are pending?"
            )

    question = st.text_area(
        "Ask a Question",
        value=suggested_question,
        height=120
    )

    # =================================
    # ASK
    # =================================

    if st.button(
        "🚀 Ask",
        use_container_width=True
    ):

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        else:

            with st.spinner(
                "Thinking..."
            ):

                try:

                    response = requests.post(
                        f"{API_URL}/chat",
                        json={
                            "question": question,
                            "role": role
                        }
                    )

                    if response.status_code == 200:

                        data = response.json()

                        answer = data.get(
                            "answer",
                            ""
                        )

                        st.session_state.messages.append(
                            {
                                "question":
                                    question,
                                "answer":
                                    answer
                            }
                        )

                        st.subheader(
                            "🤖 Answer"
                        )

                        st.success(
                            answer
                        )

                        retrieval_type = (
                            data.get(
                                "retrieval_type",
                                ""
                            )
                        )

                        st.subheader(
                            "Retrieval Type"
                        )

                        if (
                            retrieval_type
                            == "sql_rag"
                        ):

                            st.info(
                                "🔵 SQL RAG"
                            )

                        else:

                            st.success(
                                "🟢 Hybrid RAG"
                            )

                        st.subheader(
                            "📚 Sources"
                        )

                        sources = data.get(
                            "sources",
                            []
                        )

                        if not sources:

                            st.info(
                                "No sources available."
                            )

                        else:

                            for source in sources:

                                st.info(
                                    f"""
📄 Document:
{source.get('source_document')}

📑 Section:
{source.get('section_title')}

🏷 Collection:
{source.get('collection')}
"""
                                )

                    else:

                        st.error(
                            "Request failed."
                        )

                except Exception as e:

                    st.error(
                        str(e)
                    )

    # =================================
    # CHAT HISTORY
    # =================================

    st.markdown("---")

    st.subheader(
        "🕘 Chat History"
    )

    if not st.session_state.messages:

        st.info(
            "No chat history yet."
        )

    else:

        for msg in reversed(
            st.session_state.messages
        ):

            with st.expander(
                msg["question"]
            ):

                st.write(
                    msg["answer"]
                )