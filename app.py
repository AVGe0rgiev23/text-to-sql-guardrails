import pandas as pd
import streamlit as st

from shopsql.pipeline import create_pipeline
from shopsql.results import Status
from shopsql.sql_writer import WriterError

MESSAGES = {
    Status.ANSWERED: st.success,
    Status.BLOCKED: st.error,
    Status.CANNOT_ANSWER: st.info,
    Status.ERROR: st.warning,
}


@st.cache_resource
def get_pipeline():
    return create_pipeline()


def unique_names(columns):
    names = []
    for column in columns:
        name = column
        while name in names:
            name += "_"
        names.append(name)
    return names


def show_result(result):
    MESSAGES[result.status](result.message or "Here is the answer")
    if result.sql:
        st.code(result.sql, language="sql")
    if result.columns:
        st.dataframe(pd.DataFrame(result.rows, columns=unique_names(result.columns)), hide_index=True)
    if result.checks:
        st.subheader("Safety checks")
        for check in result.checks:
            icon = "✅" if check.passed else "❌"
            st.write(f"{icon} {check.name} {check.reason}")


def show_history(entries):
    st.sidebar.header("History")
    for entry in entries:
        st.sidebar.text(f"{entry['status']}: {entry['question']}")


def main():
    st.title("Ask the shop database")

    try:
        pipeline = get_pipeline()
    except WriterError as error:
        st.error(str(error))
        st.stop()

    with st.form("ask"):
        question = st.text_input("Your question", placeholder="How many orders were placed in March?")
        submitted = st.form_submit_button("Ask")

    if submitted:
        with st.spinner("Thinking..."):
            result = pipeline.ask(question)
        show_result(result)

    show_history(pipeline.log.read())


main()
