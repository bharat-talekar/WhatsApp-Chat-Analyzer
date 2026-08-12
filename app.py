import streamlit as st
import preprocessor
import helper
import matplotlib.pyplot as plt
import seaborn as sns

# Set page configuration
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (WhatsApp Theme Accent)
st.markdown("""
    <style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #25D366;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        color: #25D366;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3670/3670051.png", width=70)
st.sidebar.title("WhatsApp Analyzer")

uploaded_file = st.sidebar.file_uploader("Upload exported chat (.txt)", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")

    # Process Chat Data
    df = preprocessor.preprocessor(data)

    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')

    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Analysis Target", user_list)

    if st.sidebar.button("Analyze Chat", type="primary", use_container_width=True):

        # Header Banner
        st.markdown(f'<div class="main-header">Chat Analysis: {selected_user}</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Detailed insights, metrics, and activity visualizer.</div>',
                    unsafe_allow_html=True)

        # TOP STATISTICS METRICS

        num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Messages", f"{num_messages:,}")
        with col2:
            st.metric("Total Words", f"{words:,}")
        with col3:
            st.metric("Media Shared", f"{num_media_messages:,}")
        with col4:
            st.metric("Links Shared", f"{num_links:,}")

        st.divider()


        # MOST BUSY USER (Overall Only)

        if selected_user == 'Overall':
            st.subheader("👥 Group Participation Insights")
            x, busy_df = helper.most_busy_user(df)

            col1, col2 = st.columns([3, 2])

            with col1:
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.bar(x.index, x.values, color='#25D366', edgecolor='none')
                ax.set_ylabel("Messages")
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                plt.xticks(rotation=30, ha='right')
                st.pyplot(fig)
                plt.close(fig)

            with col2:
                st.dataframe(
                    busy_df,
                    column_config={
                        "user": "User Name",
                        "percent": st.column_config.NumberColumn("Percentage (%)", format="%.2f %%")
                    },
                    use_container_width=True,
                    hide_index=True
                )

            st.divider()


        # TIMELINES

        st.subheader("📈 Activity Timelines")
        tab1, tab2 = st.tabs(["Monthly Timeline", "Daily Timeline"])

        with tab1:
            timeline = helper.monthly_timeline(selected_user, df)
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(timeline['time'], timeline['message'], color='#128C7E', marker='o', linewidth=2)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)
            plt.close(fig)

        with tab2:
            daily_timeline = helper.daily_timeline(selected_user, df)
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='#075E54', linewidth=1.5)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)
            plt.close(fig)

        st.divider()


        # ACTIVITY MAP & HEATMAP

        st.subheader("🗓️ Activity Patterns")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Most Active Day**")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.bar(busy_day.index, busy_day.values, color='#34B7F1')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.markdown("**Most Active Month**")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.bar(busy_month.index, busy_month.values, color='#FF8C00')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)
            plt.close(fig)

        st.markdown("**Weekly Heatmap (Hour vs Day)**")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        fig, ax = plt.subplots(figsize=(10, 4))
        sns.heatmap(user_heatmap, cmap="YlGnBu", ax=ax, cbar=True)
        st.pyplot(fig)
        plt.close(fig)

        st.divider()


        # WORD & EMOJI ANALYSIS

        st.subheader("🔤 Vocabulary & Emoji Analysis")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Word Cloud**")
            df_wc = helper.create_wordcloud(selected_user, df)
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.imshow(df_wc)
            ax.axis('off')
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.markdown("**Most Common Words**")
            most_common_df = helper.most_common_words(selected_user, df)
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.barh(most_common_df[0], most_common_df[1], color='#25D366')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.invert_yaxis()
            st.pyplot(fig)
            plt.close(fig)

        st.markdown("**Emoji Breakdown**")
        emoji_df = helper.emoji_helper(selected_user, df)

        if not emoji_df.empty:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.dataframe(
                    emoji_df.rename(columns={0: "Emoji", 1: "Count"}),
                    use_container_width=True,
                    height=300
                )
            with col2:
                fig, ax = plt.subplots(figsize=(5, 5))
                ax.pie(
                    emoji_df[1].head(5),
                    labels=emoji_df[0].head(5),
                    autopct='%1.1f%%',
                    startangle=140
                )
                st.pyplot(fig)
                plt.close(fig)
        else:
            st.info("No emojis were found for this selection.")

else:
    # Empty State Instructions
    st.info("👈 Please upload a WhatsApp exported text file (`.txt`) from the sidebar to start analysis.")