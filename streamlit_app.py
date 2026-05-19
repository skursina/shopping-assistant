import streamlit as st

from llm import (
    generate_shopping_list,
    ValidationError,
    APIAccessError,
    APIServiceError,
    APITimeoutError,
    APIEmptyResponseError
)

st.set_page_config(page_title="Помощник по покупкам", page_icon="🛒")

st.title("🛒 Список покупок по блюду")

dish = st.text_area("Что приготовить?", placeholder="Например: паста карбонара")

people = st.selectbox("Количество человек", ["1", "2", "4", "6"])

output_format = st.selectbox("Формат ответа", ["Список продуктов", "Список + шаги"])

if st.button("Сгенерировать список покупок"):

    try:
        result = generate_shopping_list(
            dish=dish,
            people=people,
            output_format=output_format
        )

        st.success("Готово!")
        st.text(result)

    except ValidationError as e:
        st.warning(str(e))

    except (
        APIAccessError,
        APIServiceError,
        APITimeoutError,
        APIEmptyResponseError
    ) as e:
        st.error(str(e))

    except Exception:
        st.error(
            "Произошла непредвиденная ошибка."
        )