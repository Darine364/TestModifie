#pip install -r requirements.txt
#python -m pip install --upgrade pip
#pip install --upgrade pip
#pip install --upgrade streamlit

import streamlit as st 
import pandas as pd
from datetime import datetime, timedelta
import pytz
import re
import json
from google.oauth2.service_account import Credentials

# Lecture des fichiers Excel
url = "base_dashboard.xlsx"
commerciaux_cpt = pd.read_excel(url, sheet_name="commerciaux_cpt")
commerciaux_sgt = pd.read_excel(url, sheet_name="commerciaux_sgt")
Support = pd.read_excel(url, sheet_name="Support")
type_vente = pd.read_excel(url, sheet_name="type_vente")
produit_item = pd.read_excel(url, sheet_name="produit_item")

def main():
    st.header("REPORTING DE SUIVI DES VENTES DOB")
    st.title("Infos:")
    
    st.markdown(
        ("\nPour être performant et réussir dans ses missions,\
         il est nécessaire de consolider les objectifs. Pour cela il faut :\
             \n**Compréhension de la portée du travail** \
                 \n**Compréhension du business et de la vision de l'entreprise** \
                 \n**Compréhension du système d’évaluation** \
                     \n**Reporter fidèlement ses résultats**")
    )
    st.write("++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")

    with st.form(key="pilotage_form"):
        
        def nettoyer_chaine(chaine):
            if chaine is not None:
                chaine1 = str(chaine)
                chaine_nettoyee = chaine1.strip()
                return chaine_nettoyee if chaine_nettoyee else None
            else:
                return None
            
        def val_filtre(df, val, col_filtre, col):
            l = pd.Series(df[col].apply(lambda x: str(x)).unique()).sort_values().tolist()
            if val is not None:       
                b = df[col_filtre].apply(lambda x: str(x)) == str(val)
                l = pd.Series(df[b][col].apply(lambda x: str(x)).unique()).sort_values().tolist()
                return l

        signal = 1
        st.sidebar.title("Infos du commercial et produit:")
        commercial = st.sidebar.selectbox('Nom et prénom du commercial**',
                                           pd.Series(commerciaux_cpt['Commerciaux'].unique()).sort_values().tolist())
        
        password = nettoyer_chaine(st.sidebar.text_input("Mot de passe", type="password", max_chars=4))
        signal22 = 0
        signal23 = 1
        if password is not None and len(password) == 4:
            signal22 = 1
        else:
            st.sidebar.warning("Le mot de passe doit contenir 4 caractères non tous vides.")
            
        if signal22 == 1:
            verif = val_filtre(commerciaux_sgt, commercial, 'Commerciaux', 'Password')
            if password != verif[0]:
                st.sidebar.warning("Mot de passe incorrect")
            else:
                signal23 = 2
            
        if signal23 == 2:    
            l1 = val_filtre(commerciaux_sgt, commercial, 'Commerciaux', 'Segment')
            segment = l1[0]
        
            l11 = val_filtre(Support, commercial, "Commerciaux", 'SUPPORTS')
            support = l11[0]
        
            st.sidebar.write('<span style="color: orange;">Segment: ' + str(segment) + '</span>', unsafe_allow_html=True)
            st.sidebar.write('<span style="color: orange;">Support: ' + str(support) + '</span>', unsafe_allow_html=True)

            produit = st.sidebar.selectbox('Produit**',
                                           pd.Series(produit_item['PRODUITS'].unique()).sort_values().tolist())
            l2 = val_filtre(produit_item, produit, 'PRODUITS', 'ITEMS')
            item = st.sidebar.selectbox('Item**', l2)
            
            actions = ["JPO ONE DAY AT CUSTOMER","MUTUELLES/CORPORATIONS PROSPECTION",
                      "CODIR 01 MOIS – 01 SECTEUR D’ACTIVITÉ","CAMPAGNE PHONING",
                      "TIRS GROUPÉS","DÉPÔT COURRIERS","AUTRES ACTIONS IMPACTANTES",
                      "BUSINESS REVIEW"]
            actions = sorted(actions)
            action = st.sidebar.selectbox('Action ayant conduit à la vente**', actions)
        
            if produit in ["LL", "ICT/MESSAGING PRO"]:
                date_actuelle = datetime.now().date()
                date_livraison = st.sidebar.date_input("Date de livraison (format année/mois/jour)",
                                                       value=date_actuelle,
                                                       max_value=date_actuelle)
                date_livraison = date_livraison.strftime("%d-%m-%Y")
            else:
                date_livraison = "______"

            st.sidebar.title("Informations client:")
            l3 = val_filtre(commerciaux_cpt, commercial, 'Commerciaux', 'Client principal')
            client = st.sidebar.selectbox("Client correspondant** (sélectionner *Autre* si non précisé)",
                                          l3 + ['_Autre'])

            if client == '_Autre':
                st.sidebar.write("++++ **Section réservée à cet autre compte** ++++")
                autre_client = st.sidebar.text_input("Préciser le nom du client correspondant**", value=None)
                acct_nbr = st.sidebar.text_input("Préciser son numéro de compte**", value=None)
                def est_format_valide(ch):
                    pattern = r'^[1-4]\.\d+(\.\d+)?$'
                    return bool(re.match(pattern, ch))
                if nettoyer_chaine(acct_nbr) is not None:                
                    if not est_format_valide(nettoyer_chaine(acct_nbr)):
                        st.sidebar.write('<span style="color: red;">Format invalide (4.nnnnnn...)</span>', unsafe_allow_html=True)
                        signal = -1
            else: 
                autre_client = '______'
                l4 = val_filtre(commerciaux_cpt, client, 'Client principal', 'Compte Principal')
                acct_nbr = l4[0]
                st.sidebar.write('<span style="color: orange;">Numéro de compte: ' + str(acct_nbr) + '</span>', unsafe_allow_html=True)

            statut = st.sidebar.selectbox('Statut du compte**', ['Ancien', 'Nouveau'])
    
            st.sidebar.title("Facturation:")
            qte = st.sidebar.number_input('Quantité**', min_value=1, value=1)
        
            ttc_ht = st.sidebar.selectbox('TTC ou Hors taxe?**', ['TTC', 'HT'])
            
            if ttc_ht == "TTC":
                mt_ttc = st.sidebar.number_input("Prix Total TTC**", step=0.01, format="%.2f")
                mt_ht = None
            else:
                mt_ht = st.sidebar.number_input("Prix Total HT**", step=0.01, format="%.2f")
                mt_ttc = None

            typ_vente = st.sidebar.selectbox('Type de vente**',
                                             pd.Series(type_vente['TYPE DE VENTE'].unique()).sort_values().tolist())
            num_ticket = st.sidebar.text_input("Numéro de ticket**", value=None)

            # 📋 Nouveau bloc : Commentaire et pièce jointe
            st.sidebar.markdown("### Commentaire et pièce jointe")
            commentaire = st.sidebar.text_area("Commentaire (facultatif)")
            uploaded_file = st.sidebar.file_uploader(
                "Joindre un fichier (PDF, image ou Excel)",
                type=["pdf", "png", "jpg", "jpeg", "xlsx"],
                accept_multiple_files=False
            )

            if uploaded_file is not None:
                with open(f"uploads_{uploaded_file.name}", "wb") as f:
                    f.write(uploaded_file.getbuffer())
                st.sidebar.success(f"Fichier {uploaded_file.name} ajouté avec succès !")

            # Heure Cameroun
            cameroon_tz = pytz.timezone('Africa/Douala')
            time = datetime.now(cameroon_tz).strftime("%d-%m-%Y %H:%M:%S")
            val = pd.to_datetime(time, format="%d-%m-%Y %H:%M:%S")
            week_number = "S" + val.strftime('%V')
            
            # Dictionnaire de données
            data = {
                'Honorateur': time,
                'Nom commercial': commercial,
                'Segment': segment,
                'Produit': produit,
                'Item produit': item,
                'Date Livraison': date_livraison,
                'Support': support,
                'Numero compte': acct_nbr,
                'Autre Client': autre_client,
                'Client': client,
                'Statut du compte': statut,
                'Quantite': qte, 
                'TTC/HT': ttc_ht,
                'Prix Total TTC': mt_ttc,
                'Prix Total HT': mt_ht,
                'Numero Ticket': num_ticket,
                'Type Vente': typ_vente,
                'Semaine': week_number,
                'Action conduisant à la vente': action,
                'Commentaire': commentaire,
                'Fichier joint': uploaded_file.name if uploaded_file else None
            }

            df = pd.DataFrame(data, index=[0])
            st.dataframe(df)

            st.write('<span style="color: orange;">Veuillez vérifier le tableau avant de cliquer sur \"Envoyer\".</span>', unsafe_allow_html=True)
            
            submit_button = st.form_submit_button(label="Envoyer le formulaire")

            if submit_button:
                if signal == -1:
                    st.error("Erreur : format du numéro de compte invalide.")
                else:
                    import gspread
                    from gspread_dataframe import get_as_dataframe, set_with_dataframe

                    creds_dict = st.secrets["gcp_service_account"]
                    scopes = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
                    credentials = Credentials.from_service_account_info(creds_dict, scopes=scopes)

                    sa = gspread.authorize(credentials)
                    sh = sa.open("Reporting Des Ventes DOB")
                    worksheet = sh.worksheet("base")
                    existing_df = get_as_dataframe(worksheet, evaluate_formulas=True, dtype=str)
                    existing_df = existing_df.iloc[:, 0:len(df.columns)]  
                    existing_df = existing_df[existing_df.iloc[:, 1].notna()]
                    updated_df = pd.concat([existing_df, df], ignore_index=True)
                    set_with_dataframe(worksheet, updated_df, resize=True)
                    st.success("✅ Formulaire envoyé avec succès !")

if __name__ == '__main__':
    main()
