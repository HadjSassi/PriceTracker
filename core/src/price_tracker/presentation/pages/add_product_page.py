from __future__ import annotations

import streamlit as st

from price_tracker.application.dto import ProductDraft
from price_tracker.bootstrap import Container
from price_tracker.presentation.keys import SELECTED_PRODUCT_KEY
from price_tracker.presentation.view_helpers import product_index


def render_add_product_page(container: Container) -> None:
    st.title("Add Product")
    create_tab, recipe_tab = st.tabs(["Create product", "Record recipe"])

    with create_tab:
        with st.form("add-product"):
            title = st.text_input("Title")
            url = st.text_input("Product or service URL")
            image_url = st.text_input("Image URL", value="")
            description = st.text_area("Description", value="")
            submitted = st.form_submit_button("Save product")

        if submitted:
            if not title or not url:
                st.error("Le titre et l'URL sont obligatoires.")
            else:
                product = container.catalog_service.create_product(
                    ProductDraft(
                        title=title,
                        url=url,
                        image_url=image_url or None,
                        description=description or None,
                    )
                )
                st.session_state[SELECTED_PRODUCT_KEY] = product.id
                st.success(f"Produit ajouté : {product.title}")

    with recipe_tab:
        products = container.catalog_service.list_products()
        if not products:
            st.info("Créez d'abord un produit dans l'onglet précédent.")
            return
        selected_id = st.session_state.get(SELECTED_PRODUCT_KEY)
        selected_product = st.selectbox(
            "Product to track",
            products,
            index=product_index(products, selected_id),
            format_func=lambda item: item.title,
        )
        st.session_state[SELECTED_PRODUCT_KEY] = selected_product.id
        st.markdown(
            """
            **Instructions d'enregistrement**

            1. Cliquez sur le bouton ci-dessous.
            2. Le navigateur Playwright va s'ouvrir sur l'écran virtuel du serveur.
            3. **Ouvrez le viewer VNC** dans un nouvel onglet pour voir et interagir avec le navigateur.
            4. Naviguez manuellement jusqu'au prix.
            5. Placez la souris sur le prix puis utilisez `Alt` + `Shift` + `P`.
            6. Fermez le navigateur pour sauvegarder la recette.
            """
        )
        st.info(
            "🖥️ **Viewer VNC (écran du serveur) :** "
            "[Ouvrir dans un nouvel onglet](http://localhost:6080/vnc.html?autoconnect=true&resize=scale)"
            "\n\nOuvrez ce lien **avant** de cliquer sur le bouton ci-dessous.",
            icon="ℹ️",
        )
        if st.button("Open browser recorder", type="primary"):
            with st.spinner("Enregistrement du parcours en cours..."):
                try:
                    recipe = container.tracking_service.record_recipe(
                        selected_product.id
                    )
                except Exception as exc:  # pragma: no cover - UI feedback
                    st.error(str(exc))
                else:
                    st.success(
                        f"Recette sauvegardée avec {len(recipe.steps)} étape(s)."
                    )


