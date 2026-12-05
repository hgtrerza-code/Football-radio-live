#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les pages À propos, Mentions légales, Confidentialité et Contact dans les 6 langues du site
(en/, es/, it/, nl/, de/, ar/) à partir des pages françaises, puis relie le tout :
  - balises hreflang + sélecteur de langue sur les 8 pages (fr + 6 langues = 7 versions par page) ;
  - liens du pied de page des pages traduites (…/en/index.html etc. pointaient vers les pages françaises) ;
  - sitemap-langues-legal.xml (déclaré dans robots.txt).
Le texte est dans les dictionnaires TX ci-dessous ; pour modifier une phrase, éditer ici puis relancer.
Usage : python3 scripts/make_legal_pages.py   (depuis n'importe où ; sûr à relancer)"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.footlivepro.com/"
TODAY = "2026-12-05"
LANGS = ["en", "es", "it", "nl", "de", "ar"]
ALL = ["fr"] + LANGS
NAMES = {"fr": "Français", "en": "English", "es": "Español", "it": "Italiano", "nl": "Nederlands", "de": "Deutsch", "ar": "العربية"}
LOCALE = {"fr": "fr_FR", "en": "en_GB", "es": "es_ES", "it": "it_IT", "nl": "nl_NL", "de": "de_DE", "ar": "ar_AR"}
PAGES = ["a-propos", "mentions-legales", "confidentialite", "contact"]

# --------------------------------------------------------------------------------------------------------------
# Libellés communs (pied de page, bouton retour) — alignés sur le dictionnaire i18n.js
# --------------------------------------------------------------------------------------------------------------
COMMON = {
 "fr": dict(about="À propos", mentions="Mentions légales", privacy="Confidentialité", contact="Contact", aria="Informations légales",
            back="← Retour aux scores", cookies="Gérer les cookies"),
 "en": dict(about="About", mentions="Legal notice", privacy="Privacy", contact="Contact", aria="Legal information",
            back="← Back to scores", cookies="Manage cookies"),
 "es": dict(about="Acerca de", mentions="Aviso legal", privacy="Privacidad", contact="Contacto", aria="Información legal",
            back="← Volver a los resultados", cookies="Gestionar cookies"),
 "it": dict(about="Chi siamo", mentions="Note legali", privacy="Privacy", contact="Contatti", aria="Informazioni legali",
            back="← Torna ai risultati", cookies="Gestisci i cookie"),
 "nl": dict(about="Over ons", mentions="Juridische informatie", privacy="Privacy", contact="Contact", aria="Juridische informatie",
            back="← Terug naar de uitslagen", cookies="Cookies beheren"),
 "de": dict(about="Über uns", mentions="Impressum", privacy="Datenschutz", contact="Kontakt", aria="Rechtliche Hinweise",
            back="← Zurück zu den Ergebnissen", cookies="Cookies verwalten"),
 "ar": dict(about="من نحن", mentions="الإشعار القانوني", privacy="الخصوصية", contact="اتصل بنا", aria="معلومات قانونية",
            back="→ العودة إلى النتائج", cookies="إدارة ملفات تعريف الارتباط"),
}
DATE_NOTE = {  # "Dernière mise à jour : …" des pages Mentions légales (octobre 2026) et Confidentialité (novembre 2026)
 "fr": ("Dernière mise à jour : octobre 2026.", "Dernière mise à jour : novembre 2026. Cette politique peut évoluer ; la date ci-dessus indique la dernière version."),
 "en": ("Last updated: October 2026.", "Last updated: November 2026. This policy may change; the date above shows the latest version."),
 "es": ("Última actualización: octubre de 2026.", "Última actualización: noviembre de 2026. Esta política puede cambiar; la fecha indicada arriba corresponde a la última versión."),
 "it": ("Ultimo aggiornamento: ottobre 2026.", "Ultimo aggiornamento: novembre 2026. Questa informativa può cambiare; la data qui sopra indica l’ultima versione."),
 "nl": ("Laatst bijgewerkt: oktober 2026.", "Laatst bijgewerkt: november 2026. Dit beleid kan wijzigen; de datum hierboven geeft de laatste versie aan."),
 "de": ("Letzte Aktualisierung: Oktober 2026.", "Letzte Aktualisierung: November 2026. Diese Erklärung kann sich ändern; das obige Datum zeigt die aktuelle Fassung."),
 "ar": ("آخر تحديث: أكتوبر 2026.", "آخر تحديث: نوفمبر 2026. قد تتغيّر هذه السياسة؛ ويشير التاريخ أعلاه إلى آخر نسخة."),
}

# --------------------------------------------------------------------------------------------------------------
# Textes par page et par langue
# --------------------------------------------------------------------------------------------------------------
TX = {}

# ------------------------------------------------ CONTACT ------------------------------------------------------
TX["contact"] = {
 "fr": dict(title="Contact | FootLive Pro", desc="Contactez FootLive Pro : question, suggestion, score erroné ou demande concernant vos données.",
            h1="Contact", intro="Une question, une suggestion, un score erroné, une radio à ajouter ou une demande concernant vos données ? Écrivez-nous :",
            name="Votre nom", mail="Votre e-mail", subj="Sujet", msg="Votre message", send="Envoyer",
            note="Le bouton ouvre votre application e-mail avec le message pré-rempli. Nous répondons dans les meilleurs délais."),
 "en": dict(title="Contact | FootLive Pro", desc="Contact FootLive Pro: a question, a suggestion, a wrong score or a request about your data.",
            h1="Contact", intro="A question, a suggestion, a wrong score, a radio station to add or a request about your data? Write to us:",
            name="Your name", mail="Your email", subj="Subject", msg="Your message", send="Send",
            note="The button opens your email app with the message pre-filled. We reply as soon as we can."),
 "es": dict(title="Contacto | FootLive Pro", desc="Contacta con FootLive Pro: una pregunta, una sugerencia, un resultado erróneo o una solicitud sobre tus datos.",
            h1="Contacto", intro="¿Tienes una pregunta, una sugerencia, un resultado erróneo, una radio que añadir o una solicitud sobre tus datos? Escríbenos:",
            name="Tu nombre", mail="Tu correo electrónico", subj="Asunto", msg="Tu mensaje", send="Enviar",
            note="El botón abre tu aplicación de correo con el mensaje ya redactado. Respondemos lo antes posible."),
 "it": dict(title="Contatti | FootLive Pro", desc="Contatta FootLive Pro: una domanda, un suggerimento, un risultato errato o una richiesta sui tuoi dati.",
            h1="Contatti", intro="Hai una domanda, un suggerimento, un risultato errato, una radio da aggiungere o una richiesta sui tuoi dati? Scrivici:",
            name="Il tuo nome", mail="La tua e-mail", subj="Oggetto", msg="Il tuo messaggio", send="Invia",
            note="Il pulsante apre la tua app di posta con il messaggio già compilato. Rispondiamo il prima possibile."),
 "nl": dict(title="Contact | FootLive Pro", desc="Neem contact op met FootLive Pro: een vraag, een suggestie, een foute uitslag of een verzoek over je gegevens.",
            h1="Contact", intro="Een vraag, een suggestie, een foute uitslag, een radiozender om toe te voegen of een verzoek over je gegevens? Schrijf ons:",
            name="Je naam", mail="Je e-mailadres", subj="Onderwerp", msg="Je bericht", send="Verzenden",
            note="De knop opent je e-mailapp met het bericht al ingevuld. We antwoorden zo snel mogelijk."),
 "de": dict(title="Kontakt | FootLive Pro", desc="Kontakt zu FootLive Pro: Frage, Vorschlag, falsches Ergebnis oder Anfrage zu deinen Daten.",
            h1="Kontakt", intro="Eine Frage, ein Vorschlag, ein falsches Ergebnis, ein Radiosender zum Hinzufügen oder eine Anfrage zu deinen Daten? Schreib uns:",
            name="Dein Name", mail="Deine E-Mail", subj="Betreff", msg="Deine Nachricht", send="Senden",
            note="Die Schaltfläche öffnet deine E-Mail-App mit vorausgefüllter Nachricht. Wir antworten so schnell wie möglich."),
 "ar": dict(title="اتصل بنا | FootLive Pro", desc="تواصل مع FootLive Pro: سؤال أو اقتراح أو نتيجة خاطئة أو طلب يتعلق ببياناتك.",
            h1="اتصل بنا", intro="هل لديك سؤال أو اقتراح، أو لاحظت نتيجة خاطئة، أو تريد إضافة إذاعة، أو لديك طلب يتعلق ببياناتك؟ راسلنا:",
            name="اسمك", mail="بريدك الإلكتروني", subj="الموضوع", msg="رسالتك", send="إرسال",
            note="يفتح الزر تطبيق البريد الإلكتروني لديك والرسالة معبّأة مسبقاً. نردّ في أقرب وقت ممكن."),
}

# ------------------------------------------------ MENTIONS LÉGALES --------------------------------------------
# champs : title, desc, h1, h_pub, p_pub, p_dir, h_host, p_host, h_ip, p_ip, h_data, p_data, h_resp, p_resp, h_law, p_law
# (p_pub / p_dir / p_law contiennent des liens : {contact} = lien vers la page Contact, {mail} = adresse e-mail)
MENTIONS_FR = dict(
 title="Mentions légales | FootLive Pro", desc="Mentions légales de FootLive Pro : éditeur, hébergement, propriété intellectuelle et responsabilité.",
 h1="Mentions légales",
 h_pub="Éditeur du site",
 p_pub='Le site <b>FootLive Pro</b> (<a href="https://www.footlivepro.com/">www.footlivepro.com</a>) est édité à titre personnel et gratuit par <span class="todo">Moha\'s Team</span>.',
 p_dir='Directeur de la publication : <span class="todo">Admin</span>.<br>Contact : <a href="contact.html">page Contact</a> ou <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Hébergement",
 p_host="Le site est hébergé et distribué via GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis).",
 h_ip="Propriété intellectuelle",
 p_ip="La structure, le design, les textes et le code de FootLive Pro sont protégés. Toute reproduction sans autorisation est interdite. Les noms, logos et écussons des clubs, compétitions, médias et radios appartiennent à leurs propriétaires respectifs et sont affichés à titre informatif.",
 h_data="Données et contenus tiers",
 p_data="Les scores, classements, actualités, vidéos et flux radio proviennent de sources tierces (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser, etc.). FootLive Pro n’en contrôle ni l’exactitude, ni la disponibilité, ni l’actualisation, et ne peut être tenu responsable d’éventuelles erreurs ou retards. Les liens vers des sites externes sont fournis pour la commodité de l’utilisateur ; leur contenu relève de la responsabilité de leurs éditeurs.",
 h_resp="Responsabilité",
 p_resp="Le service est fourni « en l’état », sans garantie de disponibilité continue. FootLive Pro n’est affilié à aucun club, ligue ou diffuseur, et ne propose ni paris ni retransmission de matchs.",
 h_law="Droit applicable",
 p_law='Les présentes mentions sont soumises au droit applicable au lieu de résidence de l’éditeur. Pour toute réclamation, contactez-nous via la <a href="contact.html">page Contact</a>.',
)
TX["mentions-legales"] = {"fr": MENTIONS_FR}
TX["mentions-legales"]["en"] = dict(
 title="Legal notice | FootLive Pro", desc="FootLive Pro legal notice: publisher, hosting, intellectual property and liability.",
 h1="Legal notice",
 h_pub="Site publisher",
 p_pub='<b>FootLive Pro</b> (<a href="https://www.footlivepro.com/en/">www.footlivepro.com</a>) is published personally and free of charge by <span class="todo">Moha\'s Team</span>.',
 p_dir='Publication director: <span class="todo">Admin</span>.<br>Contact: <a href="contact.html">Contact page</a> or <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Hosting",
 p_host="The site is hosted and distributed through GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, United States).",
 h_ip="Intellectual property",
 p_ip="The structure, design, texts and code of FootLive Pro are protected. Any reproduction without permission is prohibited. The names, logos and crests of clubs, competitions, media outlets and radio stations belong to their respective owners and are shown for information purposes only.",
 h_data="Third-party data and content",
 p_data="Scores, standings, news, videos and radio streams come from third-party sources (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser, etc.). FootLive Pro does not control their accuracy, availability or timeliness and cannot be held liable for any errors or delays. Links to external sites are provided for the user’s convenience; their content is the responsibility of their publishers.",
 h_resp="Liability",
 p_resp="The service is provided “as is”, with no guarantee of continuous availability. FootLive Pro is not affiliated with any club, league or broadcaster, and offers neither betting nor live match broadcasts.",
 h_law="Applicable law",
 p_law='This notice is governed by the law applicable at the publisher’s place of residence. For any complaint, contact us via the <a href="contact.html">Contact page</a>.',
)
TX["mentions-legales"]["es"] = dict(
 title="Aviso legal | FootLive Pro", desc="Aviso legal de FootLive Pro: editor, alojamiento, propiedad intelectual y responsabilidad.",
 h1="Aviso legal",
 h_pub="Editor del sitio",
 p_pub='<b>FootLive Pro</b> (<a href="https://www.footlivepro.com/es/">www.footlivepro.com</a>) está editado a título personal y de forma gratuita por <span class="todo">Moha\'s Team</span>.',
 p_dir='Director de la publicación: <span class="todo">Admin</span>.<br>Contacto: <a href="contact.html">página de Contacto</a> o <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Alojamiento",
 p_host="El sitio está alojado y se distribuye a través de GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, Estados Unidos).",
 h_ip="Propiedad intelectual",
 p_ip="La estructura, el diseño, los textos y el código de FootLive Pro están protegidos. Queda prohibida toda reproducción sin autorización. Los nombres, logotipos y escudos de clubes, competiciones, medios y radios pertenecen a sus respectivos propietarios y se muestran únicamente con fines informativos.",
 h_data="Datos y contenidos de terceros",
 p_data="Los resultados, clasificaciones, noticias, vídeos y emisiones de radio proceden de fuentes de terceros (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser, etc.). FootLive Pro no controla su exactitud, disponibilidad ni actualización y no puede ser considerado responsable de posibles errores o retrasos. Los enlaces a sitios externos se ofrecen para comodidad del usuario; su contenido es responsabilidad de sus editores.",
 h_resp="Responsabilidad",
 p_resp="El servicio se presta «tal cual», sin garantía de disponibilidad continua. FootLive Pro no está afiliado a ningún club, liga ni emisora, y no ofrece apuestas ni retransmisión de partidos.",
 h_law="Derecho aplicable",
 p_law='Este aviso se rige por la legislación aplicable en el lugar de residencia del editor. Para cualquier reclamación, escríbenos a través de la <a href="contact.html">página de Contacto</a>.',
)
TX["mentions-legales"]["it"] = dict(
 title="Note legali | FootLive Pro", desc="Note legali di FootLive Pro: editore, hosting, proprietà intellettuale e responsabilità.",
 h1="Note legali",
 h_pub="Editore del sito",
 p_pub='<b>FootLive Pro</b> (<a href="https://www.footlivepro.com/it/">www.footlivepro.com</a>) è pubblicato a titolo personale e gratuito da <span class="todo">Moha\'s Team</span>.',
 p_dir='Direttore responsabile: <span class="todo">Admin</span>.<br>Contatti: <a href="contact.html">pagina Contatti</a> oppure <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Hosting",
 p_host="Il sito è ospitato e distribuito tramite GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, Stati Uniti).",
 h_ip="Proprietà intellettuale",
 p_ip="La struttura, il design, i testi e il codice di FootLive Pro sono protetti. È vietata qualsiasi riproduzione senza autorizzazione. I nomi, i loghi e gli stemmi di club, competizioni, media e radio appartengono ai rispettivi proprietari e sono mostrati a solo scopo informativo.",
 h_data="Dati e contenuti di terzi",
 p_data="Risultati, classifiche, notizie, video e flussi radio provengono da fonti terze (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser, ecc.). FootLive Pro non ne controlla l’esattezza, la disponibilità né l’aggiornamento e non può essere ritenuto responsabile di eventuali errori o ritardi. I link a siti esterni sono forniti per comodità dell’utente; il loro contenuto è responsabilità dei rispettivi editori.",
 h_resp="Responsabilità",
 p_resp="Il servizio è fornito «così com’è», senza garanzia di disponibilità continua. FootLive Pro non è affiliato ad alcun club, lega o emittente e non offre né scommesse né trasmissione di partite.",
 h_law="Legge applicabile",
 p_law='Le presenti note sono soggette alla legge applicabile nel luogo di residenza dell’editore. Per qualsiasi reclamo, scrivici tramite la <a href="contact.html">pagina Contatti</a>.',
)
TX["mentions-legales"]["nl"] = dict(
 title="Juridische informatie | FootLive Pro", desc="Juridische informatie van FootLive Pro: uitgever, hosting, intellectueel eigendom en aansprakelijkheid.",
 h1="Juridische informatie",
 h_pub="Uitgever van de site",
 p_pub='<b>FootLive Pro</b> (<a href="https://www.footlivepro.com/nl/">www.footlivepro.com</a>) wordt op persoonlijke titel en kosteloos uitgegeven door <span class="todo">Moha\'s Team</span>.',
 p_dir='Verantwoordelijk uitgever: <span class="todo">Admin</span>.<br>Contact: <a href="contact.html">contactpagina</a> of <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Hosting",
 p_host="De site wordt gehost en verspreid via GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, Verenigde Staten).",
 h_ip="Intellectueel eigendom",
 p_ip="De structuur, het ontwerp, de teksten en de code van FootLive Pro zijn beschermd. Elke reproductie zonder toestemming is verboden. De namen, logo’s en wapens van clubs, competities, media en radiozenders zijn eigendom van hun respectieve eigenaars en worden uitsluitend ter informatie getoond.",
 h_data="Gegevens en inhoud van derden",
 p_data="Uitslagen, standen, nieuws, video’s en radiostreams komen van externe bronnen (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser, enz.). FootLive Pro controleert de juistheid, beschikbaarheid of actualiteit ervan niet en kan niet aansprakelijk worden gesteld voor eventuele fouten of vertragingen. Links naar externe sites worden aangeboden voor het gemak van de gebruiker; de inhoud ervan valt onder de verantwoordelijkheid van de uitgevers.",
 h_resp="Aansprakelijkheid",
 p_resp="De dienst wordt geleverd “zoals hij is”, zonder garantie op continue beschikbaarheid. FootLive Pro is niet verbonden aan een club, competitie of zender en biedt geen weddenschappen of uitzendingen van wedstrijden aan.",
 h_law="Toepasselijk recht",
 p_law='Deze informatie valt onder het recht dat van toepassing is op de woonplaats van de uitgever. Neem voor een klacht contact met ons op via de <a href="contact.html">contactpagina</a>.',
)
TX["mentions-legales"]["de"] = dict(
 title="Impressum | FootLive Pro", desc="Impressum von FootLive Pro: Herausgeber, Hosting, geistiges Eigentum und Haftung.",
 h1="Impressum",
 h_pub="Herausgeber der Website",
 p_pub='<b>FootLive Pro</b> (<a href="https://www.footlivepro.com/de/">www.footlivepro.com</a>) wird privat und kostenlos von <span class="todo">Moha\'s Team</span> herausgegeben.',
 p_dir='Verantwortlich für den Inhalt: <span class="todo">Admin</span>.<br>Kontakt: <a href="contact.html">Kontaktseite</a> oder <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="Hosting",
 p_host="Die Website wird über GitHub Pages gehostet und ausgeliefert (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA).",
 h_ip="Geistiges Eigentum",
 p_ip="Struktur, Design, Texte und Code von FootLive Pro sind geschützt. Jede Vervielfältigung ohne Genehmigung ist untersagt. Namen, Logos und Wappen von Vereinen, Wettbewerben, Medien und Radiosendern gehören ihren jeweiligen Inhabern und werden nur zu Informationszwecken angezeigt.",
 h_data="Daten und Inhalte Dritter",
 p_data="Ergebnisse, Tabellen, Nachrichten, Videos und Radiostreams stammen aus Quellen Dritter (ESPN, 365Scores, TheSportsDB, openfootball, BBC Sport, The Guardian, Sky Sports, L’Équipe, YouTube, Radio-Browser usw.). FootLive Pro hat keinen Einfluss auf deren Richtigkeit, Verfügbarkeit oder Aktualität und haftet nicht für mögliche Fehler oder Verzögerungen. Links zu externen Websites dienen der Bequemlichkeit der Nutzer; für deren Inhalt sind die jeweiligen Betreiber verantwortlich.",
 h_resp="Haftung",
 p_resp="Der Dienst wird „wie besehen“ und ohne Garantie für ständige Verfügbarkeit bereitgestellt. FootLive Pro steht in keiner Verbindung zu Vereinen, Ligen oder Sendern und bietet weder Wetten noch Spielübertragungen an.",
 h_law="Anwendbares Recht",
 p_law='Diese Angaben unterliegen dem Recht, das am Wohnort des Herausgebers gilt. Bei Beschwerden schreib uns über die <a href="contact.html">Kontaktseite</a>.',
)
TX["mentions-legales"]["ar"] = dict(
 title="الإشعار القانوني | FootLive Pro", desc="الإشعار القانوني لموقع FootLive Pro: الناشر والاستضافة والملكية الفكرية والمسؤولية.",
 h1="الإشعار القانوني",
 h_pub="ناشر الموقع",
 p_pub='يصدر موقع <b>FootLive Pro</b> (<a href="https://www.footlivepro.com/ar/">www.footlivepro.com</a>) بصفة شخصية ومجاناً عن <span class="todo">Moha\'s Team</span>.',
 p_dir='مدير النشر: <span class="todo">Admin</span>.<br>للتواصل: <a href="contact.html">صفحة اتصل بنا</a> أو <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a>.',
 h_host="الاستضافة",
 p_host="يُستضاف الموقع ويُوزَّع عبر GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, الولايات المتحدة).",
 h_ip="الملكية الفكرية",
 p_ip="هيكل FootLive Pro وتصميمه ونصوصه وشيفرته محميّة. يُمنع أي نسخ دون إذن. أسماء الأندية والبطولات ووسائل الإعلام والإذاعات وشعاراتها وشاراتها ملك لأصحابها، وتُعرض لأغراض إعلامية فقط.",
 h_data="البيانات والمحتويات التابعة لجهات خارجية",
 p_data="تأتي النتائج والترتيب والأخبار والفيديوهات وبثّ الإذاعات من مصادر خارجية (ESPN وَ365Scores وTheSportsDB وopenfootball وBBC Sport وThe Guardian وSky Sports وL’Équipe وYouTube وRadio-Browser وغيرها). لا يتحكم FootLive Pro في دقّتها أو توافرها أو تحديثها، ولا يتحمل مسؤولية أي أخطاء أو تأخيرات محتملة. تُقدَّم الروابط إلى المواقع الخارجية لراحة المستخدم، ومحتواها من مسؤولية ناشريها.",
 h_resp="المسؤولية",
 p_resp="تُقدَّم الخدمة «كما هي» دون ضمان لتوافرها المستمر. لا يرتبط FootLive Pro بأي نادٍ أو رابطة أو قناة ناقلة، ولا يقدّم رهانات ولا بثّاً للمباريات.",
 h_law="القانون الواجب التطبيق",
 p_law='يخضع هذا الإشعار للقانون المعمول به في محل إقامة الناشر. لتقديم أي شكوى، راسلنا عبر <a href="contact.html">صفحة اتصل بنا</a>.',
)

# ------------------------------------------------ CONFIDENTIALITÉ ---------------------------------------------
# champs : title, desc, h1, h1_brief, p_brief, h_local, p_local, h_audience, p_audience, h_ads, p_ads1, p_ads2,
#          h_third, p_third, li1..li5, h_notif, p_notif, h_rights, p_rights, h_kids, p_kids
PRIVACY_FR = dict(
 title="Politique de confidentialité | FootLive Pro", desc="Politique de confidentialité de FootLive Pro : données stockées, mesure d’audience, publicité, services tiers et vos droits.",
 h1="Politique de confidentialité",
 h_brief="En bref",
 p_brief="FootLive Pro ne demande ni compte, ni inscription, ni paiement, et ne vend aucune donnée personnelle. Le site affiche de la publicité fournie par un partenaire tiers (voir la section « Publicité » ci-dessous).",
 h_local="Données stockées sur votre appareil",
 p_local="Pour fonctionner, le site enregistre localement dans votre navigateur (stockage local) : vos équipes favorites, ainsi qu’une copie temporaire des derniers scores pour un affichage rapide ou hors connexion. Ces données ne quittent pas votre appareil et ne nous sont pas transmises. Vous pouvez les effacer à tout moment en vidant les données du site dans votre navigateur.",
 h_audience="Mesure d’audience",
 p_audience="Nous utilisons <b>Cloudflare Web Analytics</b>, un outil de statistiques respectueux de la vie privée : il n’utilise pas de cookie, ne vous suit pas d’un site à l’autre et ne crée pas de profil individuel. Il fournit uniquement des statistiques agrégées (pages vues, pays, type d’appareil).",
 h_ads="Publicité",
 p_ads1="FootLive Pro est gratuit et financé par la publicité. Des bannières et d’autres formats publicitaires sont diffusés par un réseau publicitaire tiers (domaine <b>czernik.org</b>). Pour afficher et mesurer ces annonces, ce partenaire peut déposer ou lire des cookies et des identifiants sur votre appareil, et recevoir votre adresse IP, des informations techniques (navigateur, appareil, langue) et des données de navigation, afin d’afficher des annonces, d’en limiter la répétition et de lutter contre la fraude. Ces traitements relèvent de la politique de confidentialité de ce partenaire ; nous n’en recevons pas de données personnelles identifiantes.",
 p_ads2="Vous pouvez refuser ou supprimer les cookies publicitaires à tout moment dans les réglages de votre navigateur, ou utiliser un bloqueur de publicités. Le contenu du site reste accessible dans tous les cas.",
 h_third="Services tiers contactés par votre navigateur",
 p_third="Pour afficher le contenu, votre navigateur contacte directement des services externes, qui peuvent recevoir votre adresse IP et des informations techniques standard (navigateur, langue) selon leur propre politique de confidentialité :",
 li=["Scores, classements et actualités : ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (via rss2json), nos serveurs Cloudflare Workers.",
     "Vidéos : YouTube (mode « sans cookie » youtube-nocookie.com) et services de recherche de vidéos.",
     "Radios : Radio-Browser.info et les serveurs de diffusion des radios que vous écoutez.",
     "Publicité : réseau publicitaire tiers (czernik.org).",
     "Ressources : Google Fonts, flagcdn.com, jsDelivr, images des clubs et compétitions."],
 h_notif="Notifications",
 p_notif="Si vous suivez une équipe, le navigateur peut vous proposer d’activer les notifications d’alerte de but. L’autorisation est gérée par votre navigateur et peut être retirée à tout moment dans ses réglages.",
 h_rights="Vos droits",
 p_rights='Nous ne collectons pas de données personnelles identifiantes. Pour toute question, ou pour exercer vos droits d’accès, de rectification ou de suppression (RGPD), écrivez-nous via la <a href="contact.html">page Contact</a>.',
 h_kids="Enfants",
 p_kids="Le site est accessible à tous et ne collecte aucune donnée personnelle sur ses visiteurs, y compris les mineurs.",
)
TX["confidentialite"] = {"fr": PRIVACY_FR}
TX["confidentialite"]["en"] = dict(
 title="Privacy policy | FootLive Pro", desc="FootLive Pro privacy policy: stored data, audience measurement, advertising, third-party services and your rights.",
 h1="Privacy policy",
 h_brief="In brief",
 p_brief="FootLive Pro asks for no account, no registration and no payment, and sells no personal data. The site displays advertising supplied by a third-party partner (see the “Advertising” section below).",
 h_local="Data stored on your device",
 p_local="To work, the site saves the following locally in your browser (local storage): your favourite teams, and a temporary copy of the latest scores for fast or offline display. This data never leaves your device and is not sent to us. You can erase it at any time by clearing the site’s data in your browser.",
 h_audience="Audience measurement",
 p_audience="We use <b>Cloudflare Web Analytics</b>, a privacy-friendly statistics tool: it uses no cookies, does not track you from one site to another and does not build individual profiles. It only provides aggregated statistics (page views, country, device type).",
 h_ads="Advertising",
 p_ads1="FootLive Pro is free and funded by advertising. Banners and other ad formats are served by a third-party ad network (domain <b>czernik.org</b>). To display and measure these ads, this partner may set or read cookies and identifiers on your device, and receive your IP address, technical information (browser, device, language) and browsing data, in order to show ads, limit their repetition and fight fraud. This processing falls under that partner’s own privacy policy; we receive no identifying personal data from it.",
 p_ads2="You can refuse or delete advertising cookies at any time in your browser settings, or use an ad blocker. The site’s content remains accessible in all cases.",
 h_third="Third-party services contacted by your browser",
 p_third="To display content, your browser contacts external services directly. They may receive your IP address and standard technical information (browser, language) under their own privacy policies:",
 li=["Scores, standings and news: ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (via rss2json), our Cloudflare Workers servers.",
     "Videos: YouTube (“cookie-free” mode, youtube-nocookie.com) and video search services.",
     "Radio: Radio-Browser.info and the streaming servers of the stations you listen to.",
     "Advertising: third-party ad network (czernik.org).",
     "Resources: Google Fonts, flagcdn.com, jsDelivr, club and competition images."],
 h_notif="Notifications",
 p_notif="If you follow a team, your browser may offer to enable goal alert notifications. The permission is managed by your browser and can be withdrawn at any time in its settings.",
 h_rights="Your rights",
 p_rights='We do not collect identifying personal data. For any question, or to exercise your rights of access, rectification or erasure (GDPR), write to us via the <a href="contact.html">Contact page</a>.',
 h_kids="Children",
 p_kids="The site is open to everyone and collects no personal data about its visitors, including minors.",
)
TX["confidentialite"]["es"] = dict(
 title="Política de privacidad | FootLive Pro", desc="Política de privacidad de FootLive Pro: datos almacenados, medición de audiencia, publicidad, servicios de terceros y tus derechos.",
 h1="Política de privacidad",
 h_brief="En resumen",
 p_brief="FootLive Pro no pide cuenta, registro ni pago, y no vende ningún dato personal. El sitio muestra publicidad suministrada por un socio externo (consulta la sección «Publicidad» más abajo).",
 h_local="Datos almacenados en tu dispositivo",
 p_local="Para funcionar, el sitio guarda localmente en tu navegador (almacenamiento local) tus equipos favoritos y una copia temporal de los últimos resultados para mostrarlos con rapidez o sin conexión. Estos datos no salen de tu dispositivo y no se nos transmiten. Puedes borrarlos en cualquier momento eliminando los datos del sitio en tu navegador.",
 h_audience="Medición de audiencia",
 p_audience="Usamos <b>Cloudflare Web Analytics</b>, una herramienta de estadísticas respetuosa con la privacidad: no utiliza cookies, no te sigue de un sitio a otro y no crea perfiles individuales. Solo ofrece estadísticas agregadas (páginas vistas, país, tipo de dispositivo).",
 h_ads="Publicidad",
 p_ads1="FootLive Pro es gratuito y se financia con publicidad. Los banners y otros formatos publicitarios los sirve una red publicitaria externa (dominio <b>czernik.org</b>). Para mostrar y medir estos anuncios, este socio puede colocar o leer cookies e identificadores en tu dispositivo, y recibir tu dirección IP, información técnica (navegador, dispositivo, idioma) y datos de navegación, con el fin de mostrar anuncios, limitar su repetición y combatir el fraude. Este tratamiento se rige por la política de privacidad de dicho socio; no recibimos de él datos personales identificables.",
 p_ads2="Puedes rechazar o eliminar las cookies publicitarias en cualquier momento en los ajustes de tu navegador, o usar un bloqueador de anuncios. El contenido del sitio sigue siendo accesible en todos los casos.",
 h_third="Servicios de terceros contactados por tu navegador",
 p_third="Para mostrar el contenido, tu navegador contacta directamente con servicios externos, que pueden recibir tu dirección IP e información técnica estándar (navegador, idioma) según su propia política de privacidad:",
 li=["Resultados, clasificaciones y noticias: ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (mediante rss2json), nuestros servidores Cloudflare Workers.",
     "Vídeos: YouTube (modo «sin cookies» youtube-nocookie.com) y servicios de búsqueda de vídeos.",
     "Radios: Radio-Browser.info y los servidores de emisión de las radios que escuchas.",
     "Publicidad: red publicitaria externa (czernik.org).",
     "Recursos: Google Fonts, flagcdn.com, jsDelivr, imágenes de clubes y competiciones."],
 h_notif="Notificaciones",
 p_notif="Si sigues a un equipo, el navegador puede proponerte activar las notificaciones de alerta de gol. El permiso lo gestiona tu navegador y puedes retirarlo en cualquier momento en sus ajustes.",
 h_rights="Tus derechos",
 p_rights='No recopilamos datos personales identificables. Para cualquier duda, o para ejercer tus derechos de acceso, rectificación o supresión (RGPD), escríbenos a través de la <a href="contact.html">página de Contacto</a>.',
 h_kids="Menores",
 p_kids="El sitio es accesible para todos y no recopila ningún dato personal de sus visitantes, incluidos los menores.",
)
TX["confidentialite"]["it"] = dict(
 title="Informativa sulla privacy | FootLive Pro", desc="Informativa sulla privacy di FootLive Pro: dati memorizzati, misurazione del pubblico, pubblicità, servizi di terzi e i tuoi diritti.",
 h1="Informativa sulla privacy",
 h_brief="In breve",
 p_brief="FootLive Pro non richiede account, registrazione né pagamento e non vende alcun dato personale. Il sito mostra pubblicità fornita da un partner esterno (vedi la sezione «Pubblicità» più sotto).",
 h_local="Dati memorizzati sul tuo dispositivo",
 p_local="Per funzionare, il sito salva localmente nel tuo browser (archiviazione locale) le tue squadre preferite e una copia temporanea degli ultimi risultati, per una visualizzazione rapida o offline. Questi dati non lasciano il tuo dispositivo e non ci vengono trasmessi. Puoi cancellarli in qualsiasi momento eliminando i dati del sito nel browser.",
 h_audience="Misurazione del pubblico",
 p_audience="Usiamo <b>Cloudflare Web Analytics</b>, uno strumento di statistica rispettoso della privacy: non usa cookie, non ti segue da un sito all’altro e non crea profili individuali. Fornisce solo statistiche aggregate (pagine viste, paese, tipo di dispositivo).",
 h_ads="Pubblicità",
 p_ads1="FootLive Pro è gratuito e finanziato dalla pubblicità. Banner e altri formati pubblicitari sono diffusi da una rete pubblicitaria esterna (dominio <b>czernik.org</b>). Per mostrare e misurare questi annunci, il partner può memorizzare o leggere cookie e identificatori sul tuo dispositivo e ricevere il tuo indirizzo IP, informazioni tecniche (browser, dispositivo, lingua) e dati di navigazione, al fine di mostrare annunci, limitarne la ripetizione e contrastare le frodi. Questi trattamenti rientrano nell’informativa sulla privacy del partner; non riceviamo da esso dati personali identificativi.",
 p_ads2="Puoi rifiutare o eliminare i cookie pubblicitari in qualsiasi momento nelle impostazioni del browser, oppure usare un blocco pubblicità. Il contenuto del sito resta comunque accessibile.",
 h_third="Servizi di terzi contattati dal tuo browser",
 p_third="Per mostrare i contenuti, il tuo browser contatta direttamente servizi esterni, che possono ricevere il tuo indirizzo IP e informazioni tecniche standard (browser, lingua) secondo la rispettiva informativa sulla privacy:",
 li=["Risultati, classifiche e notizie: ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (tramite rss2json), i nostri server Cloudflare Workers.",
     "Video: YouTube (modalità «senza cookie» youtube-nocookie.com) e servizi di ricerca video.",
     "Radio: Radio-Browser.info e i server di trasmissione delle radio che ascolti.",
     "Pubblicità: rete pubblicitaria esterna (czernik.org).",
     "Risorse: Google Fonts, flagcdn.com, jsDelivr, immagini di club e competizioni."],
 h_notif="Notifiche",
 p_notif="Se segui una squadra, il browser può proporti di attivare le notifiche di allerta gol. L’autorizzazione è gestita dal tuo browser e può essere revocata in qualsiasi momento dalle sue impostazioni.",
 h_rights="I tuoi diritti",
 p_rights='Non raccogliamo dati personali identificativi. Per qualsiasi domanda, o per esercitare i tuoi diritti di accesso, rettifica o cancellazione (GDPR), scrivici tramite la <a href="contact.html">pagina Contatti</a>.',
 h_kids="Minori",
 p_kids="Il sito è accessibile a tutti e non raccoglie alcun dato personale sui visitatori, compresi i minori.",
)
TX["confidentialite"]["nl"] = dict(
 title="Privacybeleid | FootLive Pro", desc="Privacybeleid van FootLive Pro: opgeslagen gegevens, bezoekersmeting, advertenties, diensten van derden en je rechten.",
 h1="Privacybeleid",
 h_brief="In het kort",
 p_brief="FootLive Pro vraagt geen account, registratie of betaling en verkoopt geen persoonsgegevens. De site toont advertenties van een externe partner (zie het onderdeel “Advertenties” hieronder).",
 h_local="Gegevens op je apparaat",
 p_local="Om te werken slaat de site lokaal in je browser (lokale opslag) je favoriete teams op, plus een tijdelijke kopie van de laatste uitslagen voor snelle weergave of offline gebruik. Deze gegevens verlaten je apparaat niet en worden niet naar ons doorgestuurd. Je kunt ze op elk moment wissen door de sitegegevens in je browser te verwijderen.",
 h_audience="Bezoekersmeting",
 p_audience="We gebruiken <b>Cloudflare Web Analytics</b>, een privacyvriendelijke statistiektool: er worden geen cookies gebruikt, je wordt niet van site naar site gevolgd en er worden geen individuele profielen aangemaakt. De tool levert alleen geaggregeerde statistieken (paginaweergaven, land, type apparaat).",
 h_ads="Advertenties",
 p_ads1="FootLive Pro is gratis en wordt gefinancierd door advertenties. Banners en andere advertentieformaten worden getoond door een extern advertentienetwerk (domein <b>czernik.org</b>). Om deze advertenties te tonen en te meten kan deze partner cookies en identificatiemiddelen op je apparaat plaatsen of lezen, en je IP-adres, technische gegevens (browser, apparaat, taal) en surfgegevens ontvangen, om advertenties te tonen, herhaling te beperken en fraude te bestrijden. Deze verwerking valt onder het privacybeleid van die partner; wij ontvangen daaruit geen identificeerbare persoonsgegevens.",
 p_ads2="Je kunt advertentiecookies op elk moment weigeren of verwijderen in de instellingen van je browser, of een adblocker gebruiken. De inhoud van de site blijft in alle gevallen toegankelijk.",
 h_third="Diensten van derden die je browser benadert",
 p_third="Om de inhoud te tonen neemt je browser rechtstreeks contact op met externe diensten. Die kunnen je IP-adres en standaard technische gegevens (browser, taal) ontvangen volgens hun eigen privacybeleid:",
 li=["Uitslagen, standen en nieuws: ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (via rss2json), onze Cloudflare Workers-servers.",
     "Video’s: YouTube (“cookievrije” modus youtube-nocookie.com) en zoekdiensten voor video’s.",
     "Radio: Radio-Browser.info en de streamingservers van de zenders waarnaar je luistert.",
     "Advertenties: extern advertentienetwerk (czernik.org).",
     "Bronnen: Google Fonts, flagcdn.com, jsDelivr, afbeeldingen van clubs en competities."],
 h_notif="Meldingen",
 p_notif="Als je een team volgt, kan je browser voorstellen om doelpuntmeldingen in te schakelen. De toestemming wordt door je browser beheerd en kan op elk moment in de instellingen worden ingetrokken.",
 h_rights="Je rechten",
 p_rights='Wij verzamelen geen identificeerbare persoonsgegevens. Voor vragen, of om je rechten op inzage, rectificatie of verwijdering (AVG) uit te oefenen, schrijf je ons via de <a href="contact.html">contactpagina</a>.',
 h_kids="Kinderen",
 p_kids="De site is voor iedereen toegankelijk en verzamelt geen persoonsgegevens van bezoekers, ook niet van minderjarigen.",
)
TX["confidentialite"]["de"] = dict(
 title="Datenschutzerklärung | FootLive Pro", desc="Datenschutzerklärung von FootLive Pro: gespeicherte Daten, Reichweitenmessung, Werbung, Drittdienste und deine Rechte.",
 h1="Datenschutzerklärung",
 h_brief="Kurz gesagt",
 p_brief="FootLive Pro verlangt weder Konto noch Registrierung noch Zahlung und verkauft keine personenbezogenen Daten. Die Website zeigt Werbung eines externen Partners (siehe Abschnitt „Werbung“ unten).",
 h_local="Auf deinem Gerät gespeicherte Daten",
 p_local="Damit die Website funktioniert, speichert sie lokal in deinem Browser (lokaler Speicher) deine Lieblingsteams sowie eine temporäre Kopie der letzten Ergebnisse für eine schnelle Anzeige oder die Nutzung ohne Verbindung. Diese Daten verlassen dein Gerät nicht und werden nicht an uns übermittelt. Du kannst sie jederzeit löschen, indem du die Websitedaten in deinem Browser entfernst.",
 h_audience="Reichweitenmessung",
 p_audience="Wir nutzen <b>Cloudflare Web Analytics</b>, ein datenschutzfreundliches Statistikwerkzeug: Es verwendet keine Cookies, verfolgt dich nicht über mehrere Websites hinweg und erstellt keine Einzelprofile. Es liefert nur aggregierte Statistiken (Seitenaufrufe, Land, Gerätetyp).",
 h_ads="Werbung",
 p_ads1="FootLive Pro ist kostenlos und wird durch Werbung finanziert. Banner und andere Werbeformate werden von einem externen Werbenetzwerk (Domain <b>czernik.org</b>) ausgeliefert. Um diese Anzeigen darzustellen und zu messen, kann dieser Partner Cookies und Kennungen auf deinem Gerät setzen oder lesen und deine IP-Adresse, technische Informationen (Browser, Gerät, Sprache) und Nutzungsdaten erhalten, um Anzeigen auszuspielen, Wiederholungen zu begrenzen und Betrug zu bekämpfen. Diese Verarbeitung unterliegt der Datenschutzerklärung dieses Partners; wir erhalten daraus keine identifizierenden personenbezogenen Daten.",
 p_ads2="Du kannst Werbe-Cookies jederzeit in den Einstellungen deines Browsers ablehnen oder löschen oder einen Werbeblocker verwenden. Die Inhalte der Website bleiben in jedem Fall zugänglich.",
 h_third="Drittdienste, die dein Browser kontaktiert",
 p_third="Um Inhalte anzuzeigen, kontaktiert dein Browser direkt externe Dienste. Diese können deine IP-Adresse und übliche technische Informationen (Browser, Sprache) gemäß ihren eigenen Datenschutzbestimmungen erhalten:",
 li=["Ergebnisse, Tabellen und News: ESPN, 365Scores, TheSportsDB, GitHub (openfootball), BBC Sport, The Guardian, Sky Sports, L’Équipe (über rss2json), unsere Cloudflare-Workers-Server.",
     "Videos: YouTube (Modus „ohne Cookies“ youtube-nocookie.com) und Videosuchdienste.",
     "Radio: Radio-Browser.info und die Streaming-Server der Sender, die du hörst.",
     "Werbung: externes Werbenetzwerk (czernik.org).",
     "Ressourcen: Google Fonts, flagcdn.com, jsDelivr, Bilder von Vereinen und Wettbewerben."],
 h_notif="Benachrichtigungen",
 p_notif="Wenn du einem Team folgst, kann dein Browser anbieten, Torbenachrichtigungen zu aktivieren. Die Berechtigung wird von deinem Browser verwaltet und kann jederzeit in dessen Einstellungen widerrufen werden.",
 h_rights="Deine Rechte",
 p_rights='Wir erheben keine identifizierenden personenbezogenen Daten. Bei Fragen oder zur Ausübung deiner Rechte auf Auskunft, Berichtigung oder Löschung (DSGVO) schreib uns über die <a href="contact.html">Kontaktseite</a>.',
 h_kids="Kinder",
 p_kids="Die Website steht allen offen und erhebt keine personenbezogenen Daten ihrer Besucher, auch nicht von Minderjährigen.",
)
TX["confidentialite"]["ar"] = dict(
 title="سياسة الخصوصية | FootLive Pro", desc="سياسة الخصوصية في FootLive Pro: البيانات المخزّنة وقياس الجمهور والإعلانات والخدمات الخارجية وحقوقك.",
 h1="سياسة الخصوصية",
 h_brief="باختصار",
 p_brief="لا يطلب FootLive Pro حساباً ولا تسجيلاً ولا دفعاً، ولا يبيع أي بيانات شخصية. يعرض الموقع إعلانات يقدّمها شريك خارجي (انظر قسم «الإعلانات» أدناه).",
 h_local="البيانات المخزّنة على جهازك",
 p_local="لكي يعمل الموقع، يحفظ محلياً في متصفحك (التخزين المحلي) فرقك المفضلة ونسخة مؤقتة من آخر النتائج للعرض السريع أو دون اتصال. لا تغادر هذه البيانات جهازك ولا تُرسل إلينا. يمكنك مسحها في أي وقت بحذف بيانات الموقع من متصفحك.",
 h_audience="قياس الجمهور",
 p_audience="نستخدم <b>Cloudflare Web Analytics</b>، وهي أداة إحصاءات تحترم الخصوصية: لا تستخدم ملفات تعريف الارتباط، ولا تتتبعك من موقع إلى آخر، ولا تنشئ ملفات تعريف فردية. وهي تقدّم إحصاءات مجمّعة فقط (مرات مشاهدة الصفحات والبلد ونوع الجهاز).",
 h_ads="الإعلانات",
 p_ads1="FootLive Pro مجاني ويموَّل بالإعلانات. تُعرض اللافتات وأشكال الإعلانات الأخرى عبر شبكة إعلانية خارجية (النطاق <b>czernik.org</b>). ولعرض هذه الإعلانات وقياسها، قد يضع هذا الشريك ملفات تعريف الارتباط ومعرّفات على جهازك أو يقرأها، وقد يتلقى عنوان IP الخاص بك ومعلومات تقنية (المتصفح والجهاز واللغة) وبيانات التصفح، بغرض عرض الإعلانات والحد من تكرارها ومكافحة الاحتيال. تخضع هذه المعالجة لسياسة الخصوصية الخاصة بهذا الشريك، ولا نتلقى منها أي بيانات شخصية تحدد هويتك.",
 p_ads2="يمكنك رفض ملفات تعريف الارتباط الإعلانية أو حذفها في أي وقت من إعدادات المتصفح، أو استخدام مانع إعلانات. ويبقى محتوى الموقع متاحاً في جميع الحالات.",
 h_third="الخدمات الخارجية التي يتصل بها متصفحك",
 p_third="لعرض المحتوى، يتصل متصفحك مباشرة بخدمات خارجية، وقد تتلقى عنوان IP الخاص بك ومعلومات تقنية معتادة (المتصفح واللغة) وفق سياسة الخصوصية الخاصة بكل منها:",
 li=["النتائج والترتيب والأخبار: ESPN وَ365Scores وTheSportsDB وGitHub (openfootball) وBBC Sport وThe Guardian وSky Sports وL’Équipe (عبر rss2json)، وخوادم Cloudflare Workers لدينا.",
     "الفيديوهات: YouTube (وضع «بدون ملفات تعريف الارتباط» youtube-nocookie.com) وخدمات البحث عن الفيديوهات.",
     "الإذاعات: Radio-Browser.info وخوادم بثّ الإذاعات التي تستمع إليها.",
     "الإعلانات: شبكة إعلانية خارجية (czernik.org).",
     "الموارد: Google Fonts وflagcdn.com وjsDelivr وصور الأندية والبطولات."],
 h_notif="الإشعارات",
 p_notif="إذا تابعت فريقاً، فقد يقترح عليك المتصفح تفعيل إشعارات الأهداف. يُدار هذا الإذن عبر متصفحك ويمكن سحبه في أي وقت من إعداداته.",
 h_rights="حقوقك",
 p_rights='لا نجمع بيانات شخصية تحدد الهوية. لأي سؤال، أو لممارسة حقوقك في الاطلاع والتصحيح والحذف (اللائحة العامة لحماية البيانات GDPR)، راسلنا عبر <a href="contact.html">صفحة اتصل بنا</a>.',
 h_kids="الأطفال",
 p_kids="الموقع متاح للجميع ولا يجمع أي بيانات شخصية عن زواره، بمن فيهم القاصرون.",
)

# ------------------------------------------------ À PROPOS ------------------------------------------------------
# champs : title, desc, ogdesc, h1, sub, h_mission, p_mission1, p_mission2, h_who, p_who, h_data, p_data1, p_data2,
#          h_fix, p_fix, h_money, p_money, b_scores, b_tv, b_table, sr, alt
APROPOS_FR = dict(
 title="À propos de FootLive Pro | Scores de football en direct", desc="Qui est derrière FootLive Pro, d’où viennent les scores, comment le site est financé et comment nous contacter.",
 ogdesc="Qui est derrière FootLive Pro, d’où viennent les scores et comment nous contacter.", ogtitle="À propos de FootLive Pro",
 h1="À propos de FootLive Pro", sub="Scores de football en direct, classements, actualités, programme TV et radios sport.",
 h_mission="⚽ Notre mission",
 p_mission1="FootLive Pro est un site gratuit, pensé pour le téléphone, qui permet de suivre le football du monde entier : scores en direct, résultats, classements, buteurs, actualités, programme TV et radios sport.",
 p_mission2="L’objectif : donner l’information d’un match rapidement, sans inscription — l’heure, le score, les statistiques et la chaîne qui diffuse la rencontre — pour les grandes compétitions (Ligue des champions, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) comme pour de nombreux autres championnats.",
 h_who="✍️ Qui rédige le site ?",
 p_who='FootLive Pro est édité et mis à jour par la rédaction FootLive Pro. Le contenu éditorial (présentations, explications, guides) est écrit par l’équipe ; les scores, classements et statistiques sont générés automatiquement à partir de sources de données. Pour contacter la rédaction : <a href="contact.html" style="color:var(--accent)">page Contact</a>.',
 h_data="📊 D’où viennent les données ?",
 p_data1="Les scores, calendriers, statistiques et classements viennent de services de données sportives (notamment ESPN, 365Scores et TheSportsDB) et sont actualisés automatiquement pendant les matchs. Les chaînes de diffusion sont indicatives : vérifiez toujours la grille officielle du diffuseur.",
 p_data2_pre="Pour les règles et informations officielles : ", p_data2_and=" et ", p_data2_end=".",
 h_fix="🛠️ Corrections",
 p_fix='Une erreur de score, de nom d’équipe ou de chaîne ? Écrivez-nous via la <a href="contact.html" style="color:var(--accent)">page Contact</a> en indiquant le match et la date : nous vérifions et corrigeons.',
 h_money="🔒 Financement et vie privée",
 p_money='Le site est gratuit grâce à la publicité. Les annonces ne s’affichent qu’après votre accord sur les cookies, que vous pouvez modifier à tout moment via « Gérer les cookies » en bas de page. Détails : <a href="confidentialite.html" style="color:var(--accent)">politique de confidentialité</a> et <a href="mentions-legales.html" style="color:var(--accent)">mentions légales</a>.',
 b_scores="⚽ Voir les scores", b_tv="📺 Programme TV", b_table="🏆 Classements",
 sr=" : scores de football en direct, classements et radios sport",
)
TX["a-propos"] = {"fr": APROPOS_FR}
TX["a-propos"]["en"] = dict(
 title="About FootLive Pro | Live football scores", desc="Who is behind FootLive Pro, where the scores come from, how the site is funded and how to contact us.",
 ogdesc="Who is behind FootLive Pro, where the scores come from and how to contact us.", ogtitle="About FootLive Pro",
 h1="About FootLive Pro", sub="Live football scores, standings, news, TV guide and sports radio.",
 h_mission="⚽ Our mission",
 p_mission1="FootLive Pro is a free, mobile-first website for following football from around the world: live scores, results, standings, top scorers, news, TV guide and sports radio.",
 p_mission2="The goal: give you a match’s key information quickly and with no sign-up — kick-off time, score, statistics and the channel showing the game — for the major competitions (Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) as well as many other leagues.",
 h_who="✍️ Who writes the site?",
 p_who='FootLive Pro is published and updated by the FootLive Pro editorial team. The editorial content (introductions, explanations, guides) is written by the team; scores, standings and statistics are generated automatically from data sources. To reach the editors: <a href="contact.html" style="color:var(--accent)">Contact page</a>.',
 h_data="📊 Where does the data come from?",
 p_data1="Scores, fixtures, statistics and standings come from sports data services (notably ESPN, 365Scores and TheSportsDB) and are refreshed automatically during matches. Broadcast channels are indicative: always check the broadcaster’s official schedule.",
 p_data2_pre="For official rules and information: ", p_data2_and=" and ", p_data2_end=".",
 h_fix="🛠️ Corrections",
 p_fix='A wrong score, team name or channel? Write to us via the <a href="contact.html" style="color:var(--accent)">Contact page</a> with the match and the date: we check and correct it.',
 h_money="🔒 Funding and privacy",
 p_money='The site is free thanks to advertising. Ads are only shown once you agree to cookies, which you can change at any time via “Manage cookies” at the bottom of the page. Details: <a href="confidentialite.html" style="color:var(--accent)">privacy policy</a> and <a href="mentions-legales.html" style="color:var(--accent)">legal notice</a>.',
 b_scores="⚽ See the scores", b_tv="📺 TV guide", b_table="🏆 Standings",
 sr=" : live football scores, standings and sports radio",
)
TX["a-propos"]["es"] = dict(
 title="Acerca de FootLive Pro | Resultados de fútbol en directo", desc="Quién está detrás de FootLive Pro, de dónde vienen los resultados, cómo se financia el sitio y cómo contactarnos.",
 ogdesc="Quién está detrás de FootLive Pro, de dónde vienen los resultados y cómo contactarnos.", ogtitle="Acerca de FootLive Pro",
 h1="Acerca de FootLive Pro", sub="Resultados de fútbol en directo, clasificaciones, noticias, programación TV y radios deportivas.",
 h_mission="⚽ Nuestra misión",
 p_mission1="FootLive Pro es un sitio gratuito, pensado para el móvil, que permite seguir el fútbol de todo el mundo: resultados en directo, marcadores finales, clasificaciones, goleadores, noticias, programación TV y radios deportivas.",
 p_mission2="El objetivo: ofrecer la información de un partido de forma rápida y sin registro —la hora, el resultado, las estadísticas y el canal que lo emite— para las grandes competiciones (Liga de Campeones, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) y para muchas otras ligas.",
 h_who="✍️ ¿Quién escribe el sitio?",
 p_who='FootLive Pro está editado y actualizado por la redacción de FootLive Pro. El contenido editorial (presentaciones, explicaciones, guías) lo escribe el equipo; los resultados, clasificaciones y estadísticas se generan automáticamente a partir de fuentes de datos. Para contactar con la redacción: <a href="contact.html" style="color:var(--accent)">página de Contacto</a>.',
 h_data="📊 ¿De dónde vienen los datos?",
 p_data1="Los resultados, calendarios, estadísticas y clasificaciones proceden de servicios de datos deportivos (en particular ESPN, 365Scores y TheSportsDB) y se actualizan automáticamente durante los partidos. Los canales de emisión son orientativos: comprueba siempre la parrilla oficial de la emisora.",
 p_data2_pre="Para las reglas e información oficiales: ", p_data2_and=" y ", p_data2_end=".",
 h_fix="🛠️ Correcciones",
 p_fix='¿Un error en un resultado, un nombre de equipo o un canal? Escríbenos a través de la <a href="contact.html" style="color:var(--accent)">página de Contacto</a> indicando el partido y la fecha: lo comprobamos y lo corregimos.',
 h_money="🔒 Financiación y privacidad",
 p_money='El sitio es gratuito gracias a la publicidad. Los anuncios solo se muestran tras tu aceptación de las cookies, que puedes modificar en cualquier momento mediante «Gestionar cookies» al final de la página. Detalles: <a href="confidentialite.html" style="color:var(--accent)">política de privacidad</a> y <a href="mentions-legales.html" style="color:var(--accent)">aviso legal</a>.',
 b_scores="⚽ Ver los resultados", b_tv="📺 Programación TV", b_table="🏆 Clasificaciones",
 sr=" : resultados de fútbol en directo, clasificaciones y radios deportivas",
)
TX["a-propos"]["it"] = dict(
 title="Chi siamo | FootLive Pro, risultati di calcio in diretta", desc="Chi c’è dietro FootLive Pro, da dove arrivano i risultati, come si finanzia il sito e come contattarci.",
 ogdesc="Chi c’è dietro FootLive Pro, da dove arrivano i risultati e come contattarci.", ogtitle="Chi siamo – FootLive Pro",
 h1="Chi siamo", sub="Risultati di calcio in diretta, classifiche, notizie, programma TV e radio sportive.",
 h_mission="⚽ La nostra missione",
 p_mission1="FootLive Pro è un sito gratuito, pensato per lo smartphone, che permette di seguire il calcio di tutto il mondo: risultati in diretta, classifiche, marcatori, notizie, programma TV e radio sportive.",
 p_mission2="L’obiettivo: dare le informazioni su una partita in modo rapido e senza registrazione — orario, risultato, statistiche e canale che la trasmette — per le grandi competizioni (Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) e per molti altri campionati.",
 h_who="✍️ Chi scrive il sito?",
 p_who='FootLive Pro è curato e aggiornato dalla redazione di FootLive Pro. I contenuti editoriali (presentazioni, spiegazioni, guide) sono scritti dalla squadra; risultati, classifiche e statistiche sono generati automaticamente da fonti di dati. Per contattare la redazione: <a href="contact.html" style="color:var(--accent)">pagina Contatti</a>.',
 h_data="📊 Da dove arrivano i dati?",
 p_data1="Risultati, calendari, statistiche e classifiche provengono da servizi di dati sportivi (in particolare ESPN, 365Scores e TheSportsDB) e sono aggiornati automaticamente durante le partite. I canali di trasmissione sono indicativi: verifica sempre il palinsesto ufficiale dell’emittente.",
 p_data2_pre="Per regole e informazioni ufficiali: ", p_data2_and=" e ", p_data2_end=".",
 h_fix="🛠️ Correzioni",
 p_fix='Un errore in un risultato, in un nome di squadra o in un canale? Scrivici tramite la <a href="contact.html" style="color:var(--accent)">pagina Contatti</a> indicando partita e data: verifichiamo e correggiamo.',
 h_money="🔒 Finanziamento e privacy",
 p_money='Il sito è gratuito grazie alla pubblicità. Gli annunci vengono mostrati solo dopo il tuo consenso ai cookie, che puoi modificare in qualsiasi momento tramite «Gestisci i cookie» in fondo alla pagina. Dettagli: <a href="confidentialite.html" style="color:var(--accent)">informativa sulla privacy</a> e <a href="mentions-legales.html" style="color:var(--accent)">note legali</a>.',
 b_scores="⚽ Vedi i risultati", b_tv="📺 Programma TV", b_table="🏆 Classifiche",
 sr=" : risultati di calcio in diretta, classifiche e radio sportive",
)
TX["a-propos"]["nl"] = dict(
 title="Over FootLive Pro | Live voetbaluitslagen", desc="Wie er achter FootLive Pro zit, waar de uitslagen vandaan komen, hoe de site wordt gefinancierd en hoe je contact opneemt.",
 ogdesc="Wie er achter FootLive Pro zit, waar de uitslagen vandaan komen en hoe je contact opneemt.", ogtitle="Over FootLive Pro",
 h1="Over FootLive Pro", sub="Live voetbaluitslagen, standen, nieuws, tv-gids en sportradio.",
 h_mission="⚽ Onze missie",
 p_mission1="FootLive Pro is een gratis site, gemaakt voor de telefoon, waarmee je het voetbal van over de hele wereld volgt: live uitslagen, resultaten, standen, topscorers, nieuws, tv-gids en sportradio.",
 p_mission2="Het doel: de informatie over een wedstrijd snel en zonder registratie geven — de tijd, de stand, de statistieken en de zender die de wedstrijd uitzendt — voor de grote competities (Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) en voor vele andere competities.",
 h_who="✍️ Wie schrijft de site?",
 p_who='FootLive Pro wordt uitgegeven en bijgewerkt door de redactie van FootLive Pro. De redactionele inhoud (introducties, uitleg, gidsen) wordt door het team geschreven; uitslagen, standen en statistieken worden automatisch gegenereerd uit gegevensbronnen. Contact met de redactie: <a href="contact.html" style="color:var(--accent)">contactpagina</a>.',
 h_data="📊 Waar komen de gegevens vandaan?",
 p_data1="Uitslagen, speelschema’s, statistieken en standen komen van sportdataservices (onder meer ESPN, 365Scores en TheSportsDB) en worden tijdens wedstrijden automatisch bijgewerkt. De zenders zijn indicatief: controleer altijd het officiële programma van de zender.",
 p_data2_pre="Voor officiële regels en informatie: ", p_data2_and=" en ", p_data2_end=".",
 h_fix="🛠️ Correcties",
 p_fix='Een fout in een uitslag, teamnaam of zender? Schrijf ons via de <a href="contact.html" style="color:var(--accent)">contactpagina</a> met de wedstrijd en de datum: wij controleren en corrigeren.',
 h_money="🔒 Financiering en privacy",
 p_money='De site is gratis dankzij advertenties. Advertenties verschijnen pas nadat je akkoord gaat met cookies; die keuze kun je op elk moment wijzigen via “Cookies beheren” onderaan de pagina. Details: <a href="confidentialite.html" style="color:var(--accent)">privacybeleid</a> en <a href="mentions-legales.html" style="color:var(--accent)">juridische informatie</a>.',
 b_scores="⚽ Bekijk de uitslagen", b_tv="📺 TV-gids", b_table="🏆 Standen",
 sr=" : live voetbaluitslagen, standen en sportradio",
)
TX["a-propos"]["de"] = dict(
 title="Über FootLive Pro | Fußball-Ergebnisse live", desc="Wer hinter FootLive Pro steckt, woher die Ergebnisse stammen, wie die Website finanziert wird und wie du uns erreichst.",
 ogdesc="Wer hinter FootLive Pro steckt, woher die Ergebnisse stammen und wie du uns erreichst.", ogtitle="Über FootLive Pro",
 h1="Über FootLive Pro", sub="Fußball-Ergebnisse live, Tabellen, News, TV-Programm und Sportradio.",
 h_mission="⚽ Unsere Mission",
 p_mission1="FootLive Pro ist eine kostenlose, fürs Smartphone gedachte Website, mit der du den Fußball der ganzen Welt verfolgst: Live-Ergebnisse, Resultate, Tabellen, Torjäger, News, TV-Programm und Sportradio.",
 p_mission2="Das Ziel: die Informationen zu einem Spiel schnell und ohne Anmeldung liefern — Uhrzeit, Ergebnis, Statistiken und den übertragenden Sender — für die großen Wettbewerbe (Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Europa League, Conference League, Liga Portugal, Botola Pro) ebenso wie für viele weitere Ligen.",
 h_who="✍️ Wer schreibt die Website?",
 p_who='FootLive Pro wird von der FootLive-Pro-Redaktion herausgegeben und aktualisiert. Die redaktionellen Inhalte (Vorstellungen, Erklärungen, Ratgeber) schreibt das Team; Ergebnisse, Tabellen und Statistiken werden automatisch aus Datenquellen erzeugt. Zur Redaktion: <a href="contact.html" style="color:var(--accent)">Kontaktseite</a>.',
 h_data="📊 Woher stammen die Daten?",
 p_data1="Ergebnisse, Spielpläne, Statistiken und Tabellen stammen von Sportdatendiensten (insbesondere ESPN, 365Scores und TheSportsDB) und werden während der Spiele automatisch aktualisiert. Die Übertragungssender sind unverbindlich: Prüfe immer das offizielle Programm des Senders.",
 p_data2_pre="Für offizielle Regeln und Informationen: ", p_data2_and=" und ", p_data2_end=".",
 h_fix="🛠️ Korrekturen",
 p_fix='Ein Fehler bei einem Ergebnis, einem Teamnamen oder einem Sender? Schreib uns über die <a href="contact.html" style="color:var(--accent)">Kontaktseite</a> mit Spiel und Datum: Wir prüfen und korrigieren.',
 h_money="🔒 Finanzierung und Datenschutz",
 p_money='Die Website ist dank Werbung kostenlos. Anzeigen erscheinen erst nach deiner Zustimmung zu Cookies, die du jederzeit über „Cookies verwalten“ am Seitenende ändern kannst. Details: <a href="confidentialite.html" style="color:var(--accent)">Datenschutzerklärung</a> und <a href="mentions-legales.html" style="color:var(--accent)">Impressum</a>.',
 b_scores="⚽ Ergebnisse ansehen", b_tv="📺 TV-Programm", b_table="🏆 Tabellen",
 sr=" : Fußball-Ergebnisse live, Tabellen und Sportradio",
)
TX["a-propos"]["ar"] = dict(
 title="من نحن | FootLive Pro – نتائج كرة القدم المباشرة", desc="من يقف وراء FootLive Pro، ومن أين تأتي النتائج، وكيف يُموَّل الموقع، وكيف تتواصل معنا.",
 ogdesc="من يقف وراء FootLive Pro، ومن أين تأتي النتائج، وكيف تتواصل معنا.", ogtitle="من نحن – FootLive Pro",
 h1="من نحن", sub="نتائج كرة القدم المباشرة والترتيب والأخبار وبرنامج التلفزيون والراديو الرياضي.",
 h_mission="⚽ مهمتنا",
 p_mission1="FootLive Pro موقع مجاني مصمَّم للهاتف يتيح متابعة كرة القدم في العالم كله: نتائج مباشرة وجداول ترتيب وهدافون وأخبار وبرنامج تلفزيوني وإذاعات رياضية.",
 p_mission2="هدفنا أن نقدّم معلومات المباراة بسرعة ودون تسجيل — الموعد والنتيجة والإحصاءات والقناة الناقلة — للبطولات الكبرى (دوري أبطال أوروبا، الدوري الإنجليزي الممتاز، الليغا، الدوري الإيطالي، الدوري الألماني، الدوري الفرنسي، الدوري الأوروبي، دوري المؤتمر الأوروبي، الدوري البرتغالي، البطولة المغربية) وللعديد من الدوريات الأخرى.",
 h_who="✍️ من يكتب محتوى الموقع؟",
 p_who='يصدر FootLive Pro ويُحدَّث من قِبل هيئة تحرير FootLive Pro. يكتب الفريق المحتوى التحريري (التعريفات والشروح والأدلة)، بينما تُولَّد النتائج والترتيب والإحصاءات تلقائياً من مصادر البيانات. للتواصل مع التحرير: <a href="contact.html" style="color:var(--accent)">صفحة اتصل بنا</a>.',
 h_data="📊 من أين تأتي البيانات؟",
 p_data1="تأتي النتائج والجداول والإحصاءات والترتيب من خدمات بيانات رياضية (ومنها ESPN وَ365Scores وTheSportsDB) وتُحدَّث تلقائياً أثناء المباريات. القنوات الناقلة إرشادية: تحقّق دائماً من الجدول الرسمي للقناة.",
 p_data2_pre="للاطلاع على القوانين والمعلومات الرسمية: ", p_data2_and=" وَ", p_data2_end=".",
 h_fix="🛠️ التصحيحات",
 p_fix='هل لاحظت خطأً في نتيجة أو اسم فريق أو قناة؟ راسلنا عبر <a href="contact.html" style="color:var(--accent)">صفحة اتصل بنا</a> مع ذكر المباراة وتاريخها: سنتحقق ونصحّح.',
 h_money="🔒 التمويل والخصوصية",
 p_money='الموقع مجاني بفضل الإعلانات. لا تظهر الإعلانات إلا بعد موافقتك على ملفات تعريف الارتباط، ويمكنك تغيير اختيارك في أي وقت عبر «إدارة ملفات تعريف الارتباط» أسفل الصفحة. التفاصيل: <a href="confidentialite.html" style="color:var(--accent)">سياسة الخصوصية</a> وَ<a href="mentions-legales.html" style="color:var(--accent)">الإشعار القانوني</a>.',
 b_scores="⚽ عرض النتائج", b_tv="📺 برنامج التلفزيون", b_table="🏆 الترتيب",
 sr=" : نتائج كرة القدم المباشرة والترتيب والراديو الرياضي",
)


# --------------------------------------------------------------------------------------------------------------
# Outils
# --------------------------------------------------------------------------------------------------------------
def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8", newline="").write(s)


def esc(s):
    return html.escape(s, quote=True)


def page_url(lang, page):
    return SITE + ("" if lang == "fr" else lang + "/") + page + ".html"


def hreflang_block(page, indent="    "):
    out = "".join('%s<link rel="alternate" hreflang="%s" href="%s">\n' % (indent, l, page_url(l, page)) for l in ALL)
    return out + '%s<link rel="alternate" hreflang="x-default" href="%s">\n' % (indent, page_url("fr", page))


def lang_nav(page, cur):
    items = "".join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (
        "/" + ("" if l == "fr" else l + "/") + page + ".html", l, l, ' aria-current="true"' if l == cur else "", NAMES[l]) for l in ALL)
    return '<nav class="lang-links" aria-label="Language">%s</nav>' % items


LANG_CSS = (".lang-links{display:flex;flex-wrap:wrap;gap:6px 14px;justify-content:center;margin:0 0 .8rem;font-size:.8rem}"
            ".lang-links a{color:var(--text-muted,#9aa6bd);text-decoration:none}"
            ".lang-links a[aria-current]{color:var(--accent,#3b82f6);font-weight:700}")
RTL_CSS = ("[dir=rtl] body{text-align:right}[dir=rtl] .sec-title{padding-left:0;padding-right:12px}"
           "[dir=rtl] .sec-title::before{left:auto;right:0}[dir=rtl] .legal ul{padding-left:0;padding-right:1.2rem}"
           "[dir=rtl] .cform input,[dir=rtl] .cform textarea{text-align:right}")


def footer_simple(lang, page, with_about):
    c = COMMON[lang]
    links = ('<a href="a-propos.html">%s</a>' % c["about"] if with_about else "") + \
            '<a href="mentions-legales.html">%s</a><a href="confidentialite.html">%s</a><a href="contact.html">%s</a>' % (c["mentions"], c["privacy"], c["contact"])
    return ('<footer><div class="container">%s<nav class="legal-links" aria-label="%s">%s</nav><p>FootLive Pro © 2026</p></div></footer>'
            % (lang_nav(page, lang), esc(c["aria"]), links))


def li_html(items):
    return "".join("<li>%s</li>" % i for i in items)


# --------------------------------------------------------------------------------------------------------------
# Contenu principal des 3 pages « simples » (contact, mentions légales, confidentialité)
# --------------------------------------------------------------------------------------------------------------
def main_contact(lang):
    t, c = TX["contact"][lang], COMMON[lang]
    return ('<main class="container">\n<h1 class="sec-title">✉️ %s</h1>\n<div class="legal">\n'
            '            <p>%s</p>\n            <p>📧 <a href="mailto:contact@footlivepro.com">contact@footlivepro.com</a></p>\n'
            '            <form class="cform" id="contact-form">\n'
            '                <input type="text" id="cf-name" placeholder="%s" autocomplete="name" required>\n'
            '                <input type="email" id="cf-mail" placeholder="%s" autocomplete="email" required>\n'
            '                <input type="text" id="cf-subj" placeholder="%s" required>\n'
            '                <textarea id="cf-msg" placeholder="%s" required></textarea>\n'
            '                <button type="submit" class="btn-action btn-accent">%s</button>\n            </form>\n'
            '            <p class="note">%s</p>\n        </div>\n'
            '<p><a class="btn-action btn-accent" style="display:inline-block;padding:10px 20px;text-decoration:none" href="%s">%s</a></p>\n</main>\n'
            % (t["h1"], t["intro"], esc(t["name"]), esc(t["mail"]), esc(t["subj"]), esc(t["msg"]), t["send"], t["note"],
               "/" if lang == "fr" else "/%s/" % lang, c["back"]))


def main_mentions(lang):
    t, c = TX["mentions-legales"][lang], COMMON[lang]
    return ('<main class="container">\n<h1 class="sec-title">⚖️ %s</h1>\n<div class="legal">\n'
            '<h3>%s</h3>\n<p>%s</p>\n<p>%s</p>\n<h3>%s</h3>\n<p>%s</p>\n<h3>%s</h3>\n<p>%s</p>\n'
            '<h3>%s</h3>\n<p>%s</p>\n<h3>%s</h3>\n<p>%s</p>\n<h3>%s</h3>\n<p>%s</p>\n<p class="note">%s</p>\n</div>\n'
            '<p><a class="btn-action btn-accent" style="display:inline-block;padding:10px 20px;text-decoration:none" href="%s">%s</a></p>\n</main>\n'
            % (t["h1"], t["h_pub"], t["p_pub"], t["p_dir"], t["h_host"], t["p_host"], t["h_ip"], t["p_ip"], t["h_data"], t["p_data"],
               t["h_resp"], t["p_resp"], t["h_law"], t["p_law"], DATE_NOTE[lang][0], "/" if lang == "fr" else "/%s/" % lang, c["back"]))


def main_privacy(lang):
    t, c = TX["confidentialite"][lang], COMMON[lang]
    return ('<main class="container">\n<h1 class="sec-title">🔒 %s</h1>\n<div class="legal">\n'
            '            <h3>%s</h3>\n            <p>%s</p>\n            <h3>%s</h3>\n            <p>%s</p>\n'
            '            <h3>%s</h3>\n            <p>%s</p>\n            <h3>%s</h3>\n            <p>%s</p>\n            <p>%s</p>\n'
            '            <h3>%s</h3>\n            <p>%s</p>\n            <ul>\n                %s\n            </ul>\n'
            '            <h3>%s</h3>\n            <p>%s</p>\n            <h3>%s</h3>\n            <p>%s</p>\n            <h3>%s</h3>\n            <p>%s</p>\n'
            '            <p class="note">%s</p>\n        </div>\n'
            '<p><a class="btn-action btn-accent" style="display:inline-block;padding:10px 20px;text-decoration:none" href="%s">%s</a></p>\n</main>\n'
            % (t["h1"], t["h_brief"], t["p_brief"], t["h_local"], t["p_local"], t["h_audience"], t["p_audience"], t["h_ads"], t["p_ads1"], t["p_ads2"],
               t["h_third"], t["p_third"], "\n                ".join("<li>%s</li>" % i for i in t["li"]),
               t["h_notif"], t["p_notif"], t["h_rights"], t["p_rights"], t["h_kids"], t["p_kids"], DATE_NOTE[lang][1],
               "/" if lang == "fr" else "/%s/" % lang, c["back"]))


MAIN = {"contact": main_contact, "mentions-legales": main_mentions, "confidentialite": main_privacy}
MAIN_RE = re.compile(r"<main class=\"container\">.*?</main>\n", re.S)
FOOT_RE = re.compile(r"<footer>.*?</footer>", re.S)


def build_simple(lang, page, fr_src):
    """Page simple (contact / mentions légales / confidentialité) dans la langue donnée, à partir de la page française."""
    t = TX[page][lang]
    s = fr_src
    s = s.replace('<html lang="fr">', '<html lang="%s"%s>' % (lang, ' dir="rtl"' if lang == "ar" else ""), 1)
    s = re.sub(r"<title>[^<]*</title>", lambda m: "<title>%s</title>" % esc(t["title"]), s, 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % esc(t["desc"]), s, 1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % page_url(lang, page), s, 1)
    s = HREF_RE.sub("", s)
    s = s.replace('<link rel="canonical" href="%s">' % page_url(lang, page),
                  '<link rel="canonical" href="%s">\n%s' % (page_url(lang, page), hreflang_block(page).rstrip("\n")), 1)
    if "</style>" in s and LANG_CSS not in s:
        s = s.replace("</style>", LANG_CSS + (RTL_CSS if lang == "ar" else "") + "\n</style>", 1)
    s = s.replace('<a class="brand" href="/">', '<a class="brand" href="%s">' % ("/" if lang == "fr" else "/%s/" % lang), 1)
    s = s.replace('<link rel="manifest" href="manifest.webmanifest">', '<link rel="manifest" href="/manifest.webmanifest">')
    s = MAIN_RE.sub(lambda m: MAIN[page](lang), s, 1)
    s = FOOT_RE.sub(lambda m: footer_simple(lang, page, True), s, 1)
    return s


HREF_RE = re.compile(r'[ \t]*<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?')


# --------------------------------------------------------------------------------------------------------------
# Page À propos : coque complète de l'application (en-tête, onglets, bandeau cookies) reprise de l'accueil traduit
# --------------------------------------------------------------------------------------------------------------
def i18n_dict():
    src = rd("i18n.js")
    return json.loads(re.search(r"var D=(\{.*?\});\nvar L=", src, re.S).group(1))


def build_apropos(lang, fr_src, D, home):
    t = TX["a-propos"][lang]
    c = COMMON[lang]
    d = D.get(lang, {})
    tr = lambda s: d.get(s, s) if lang != "fr" else s
    u = page_url(lang, "a-propos")
    s = fr_src
    s = s.replace('<html lang="fr" class="nosplash">', '<html lang="%s" dir="%s" class="nosplash">' % (lang, "rtl" if lang == "ar" else "ltr"), 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % esc(t["desc"]), s, 1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % u, s, 1)
    s = re.sub(r'(?:[ \t]*<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n)+', lambda m: hreflang_block("a-propos"), s, 1)
    s = re.sub(r'(<meta property="og:locale" content=)"[^"]*"', r'\1"%s"' % LOCALE[lang], s, 1)
    s = re.sub(r'(<meta property="og:url" content=)"[^"]*"', r'\1"%s"' % u, s, 1)
    s = re.sub(r'(<meta property="og:title" content=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc(t["ogtitle"])), s, 1)
    s = re.sub(r'(<meta property="og:description" content=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc(t["ogdesc"])), s, 1)
    s = re.sub(r'(<meta name="twitter:title" content=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc(t["ogtitle"])), s, 1)
    s = re.sub(r'(<meta name="twitter:description" content=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc(t["ogdesc"])), s, 1)
    s = re.sub(r'(<meta property="og:image:alt" content=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc("FootLive Pro")), s, 1)
    s = re.sub(r"<title>[^<]*</title>", lambda m: "<title>%s</title>" % esc(t["title"]), s, 1)
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "url": u, "name": t["ogtitle"], "inLanguage": lang,
          "about": {"@type": "Organization", "name": "FootLive Pro", "url": SITE}}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False, separators=(",", ":")), s, 1, flags=re.S)
    # en-tête : texte pour lecteurs d'écran
    s = s.replace('<span class="sr-only"> : scores de football en direct, classements et radios sport</span>',
                  '<span class="sr-only">%s</span>' % esc(t["sr"]), 1)
    s = s.replace('<a href="./" style="display:flex', '<a href="./" style="display:flex', 1)
    # barres d'onglets et compétitions : celles de l'accueil traduit (libellés « Matchs du jour » / « Sélections » déjà dans la langue)
    nav = re.search(r'<nav id="tabbar".*?</div></nav>', home, re.S).group(0)
    nav = nav.replace(' class="on"', "").replace(' aria-current="page"', "")
    nav = nav.replace('href="#clubs"', 'href="./#clubs"').replace('href="#buteurs"', 'href="./#buteurs"')
    s = re.sub(r'<nav id="tabbar".*?</div></nav>', lambda m: nav, s, 1, flags=re.S)
    comp = re.search(r'<nav id="compbar".*?</div></nav>', home, re.S).group(0)
    s = re.sub(r'<nav id="compbar".*?</div></nav>', lambda m: comp, s, 1, flags=re.S)
    s = s.replace('aria-label="Navigation du site"', 'aria-label="%s"' % esc(tr("Navigation du site")))
    s = s.replace('aria-label="Meilleures compétitions"', 'aria-label="%s"' % esc(tr("Meilleures compétitions")))
    # contenu principal
    card = 'style="background:var(--bg-card);border:1px solid var(--border);border-radius:14px;padding:14px 16px;margin-bottom:10px;line-height:1.7;font-size:.92rem;color:var(--text-main)"'
    link = lambda href, label: '<a href="%s" target="_blank" rel="noopener" style="color:var(--accent)">%s</a>' % (href, label)
    main = (
        '<h1 style="font-size:1.4rem;margin:1.2rem 0 .2rem;letter-spacing:-.3px">%s</h1>\n'
        '<p style="color:var(--text-muted);font-size:.85rem;margin-bottom:.4rem">%s</p>\n\n'
        '<div class="sec-title">%s</div>\n<div %s><p>%s</p>\n<p style="margin-top:.6rem">%s</p></div>\n\n'
        '<div class="sec-title">%s</div>\n<div %s><p>%s</p></div>\n\n'
        '<div class="sec-title">%s</div>\n<div %s><p>%s</p>\n<p style="margin-top:.6rem">%s%s%s%s%s%s</p></div>\n\n'
        '<div class="sec-title">%s</div>\n<div %s><p>%s</p></div>\n\n'
        '<div class="sec-title">%s</div>\n<div %s><p>%s</p></div>\n\n'
        '<div style="display:flex;flex-wrap:wrap;gap:8px;margin:1rem 0 .4rem">\n'
        '<a class="btn-action btn-accent" href="./" style="text-decoration:none">%s</a>\n'
        '<a class="btn-action" href="programme-tv.html" style="text-decoration:none">%s</a>\n'
        '<a class="btn-action" href="classements.html" style="text-decoration:none">%s</a>\n</div>\n'
        % (t["h1"], t["sub"], t["h_mission"], card, t["p_mission1"], t["p_mission2"], t["h_who"], card, t["p_who"],
           t["h_data"], card, t["p_data1"], t["p_data2_pre"], link("https://www.theifab.com", "IFAB"), ", ",
           link("https://www.fifa.com", "FIFA"), t["p_data2_and"], link("https://www.uefa.com", "UEFA") + t["p_data2_end"],
           t["h_fix"], card, t["p_fix"], t["h_money"], card, t["p_money"], t["b_scores"], t["b_tv"], t["b_table"]))
    s = re.sub(r'<h1 style="font-size:1\.4rem.*?(?=</main>)', lambda m: main, s, 1, flags=re.S)
    # pied de page + bandeau cookies
    foot = ('<footer><div class="container">%s<nav class="legal-links" aria-label="%s"><a href="a-propos.html">%s</a><a href="mentions-legales.html">%s</a>'
            '<a href="confidentialite.html">%s</a><a href="contact.html">%s</a><a href="#" id="cookie-reset">%s</a></nav><p>FootLive Pro © 2026 — <span id="updated"></span></p></div></footer>'
            % (lang_nav("a-propos", lang), esc(c["aria"]), c["about"], c["mentions"], c["privacy"], c["contact"], esc(tr("Gérer les cookies"))))
    s = FOOT_RE.sub(lambda m: foot, s, 1)
    banner_txt = tr("FootLive Pro est gratuit grâce à la publicité. Nos partenaires publicitaires peuvent utiliser des cookies pour afficher des annonces. Acceptez-vous ? Vous pouvez changer d’avis à tout moment via « Gérer les cookies » en bas de page.")
    s = re.sub(r'(<div id="cookie-banner"[^>]*aria-label=)"[^"]*"', lambda m: '%s"%s"' % (m.group(1), esc(tr("Choix des cookies publicitaires"))), s, 1)
    s = re.sub(r'(<div class="cb-in"><p>).*?(<a href="confidentialite.html">).*?(</a></p>)',
               lambda m: m.group(1) + banner_txt + " " + m.group(2) + esc(tr("En savoir plus")) + m.group(3), s, 1, flags=re.S)
    s = s.replace('id="cb-no">Refuser</button>', 'id="cb-no">%s</button>' % esc(tr("Refuser")), 1)
    s = s.replace('id="cb-yes">Accepter</button>', 'id="cb-yes">%s</button>' % esc(tr("Accepter")), 1)
    # libellés « Plus » du menu mobile : le script les choisit déjà par langue (<html lang>) ; i18n.js traduit le reste
    if lang != "fr" and "/i18n.js" not in s:   # en fin de <body> : i18n.js observe document.body
        s = s.replace("</body>", '<script src="/i18n.js?v=1"></script>\n</body>', 1)
    return s


# --------------------------------------------------------------------------------------------------------------
# Pages françaises : hreflang + sélecteur de langue
# --------------------------------------------------------------------------------------------------------------
def update_fr(page, fr_src):
    s = fr_src
    if page == "a-propos":
        s2 = re.sub(r'(?:[ \t]*<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n)+', lambda m: hreflang_block(page), s, 1)
        if "lang-links" not in s2:
            s2 = FOOT_RE.sub(lambda m: m.group(0).replace('<nav class="legal-links"', lang_nav(page, "fr") + '<nav class="legal-links"', 1), s2, 1)
        if LANG_CSS not in s2 and ".lang-links{" not in s2:
            s2 = s2.replace("</style>", LANG_CSS + "\n</style>", 1)
    else:
        s2 = HREF_RE.sub("", s)
        s2 = s2.replace('<link rel="canonical" href="%s">' % page_url("fr", page), '<link rel="canonical" href="%s">\n%s' % (page_url("fr", page), hreflang_block(page).rstrip("\n")), 1)
        if LANG_CSS not in s2:
            s2 = s2.replace("</style>", LANG_CSS + "\n</style>", 1)
        s2 = FOOT_RE.sub(lambda m: footer_simple("fr", page, True), s2, 1)
        s2 = s2.replace("<title>", "<title>", 1)
    return s2


def update_lang_footers():
    """Pages traduites existantes : le pied de page pointait vers les pages françaises (../a-propos.html…)."""
    n = 0
    for lang in LANGS:
        folder = os.path.join(ROOT, lang)
        for f in sorted(os.listdir(folder)):
            if not f.endswith(".html"):
                continue
            p = os.path.join(folder, f)
            s = open(p, encoding="utf-8").read()
            o = s
            for page in PAGES:
                s = s.replace('href="../%s.html"' % page, 'href="%s.html"' % page)
            s = s.replace('href="/a-propos.html"', 'href="/%s/a-propos.html"' % lang) if f.startswith("matchs") else s
            if s != o:
                open(p, "w", encoding="utf-8", newline="").write(s)
                n += 1
        mdir = os.path.join(folder, "matchs")
        if os.path.isdir(mdir):
            for f in sorted(os.listdir(mdir)):
                if not f.endswith(".html"):
                    continue
                p = os.path.join(mdir, f)
                s = open(p, encoding="utf-8").read()
                o = s
                for page in PAGES:
                    s = s.replace('href="/%s.html"' % page, 'href="/%s/%s.html"' % (lang, page))
                if s != o:
                    open(p, "w", encoding="utf-8", newline="").write(s)
                    n += 1
    print("pages traduites dont les liens légaux ont été corrigés :", n)


def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n']
    for page in PAGES:
        alt = "".join('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>\n' % (l, page_url(l, page)) for l in ALL) + \
              '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n' % page_url("fr", page)
        for l in LANGS:   # les URL françaises restent déclarées dans sitemap.xml
            out.append("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n%s  </url>\n" % (page_url(l, page), TODAY, alt))
    out.append("</urlset>\n")
    wr("sitemap-langues-legal.xml", "".join(out))
    idx = rd("sitemap-index.xml")
    if "sitemap-langues-legal.xml" not in idx:
        entry = "  <sitemap>\n    <loc>%ssitemap-langues-legal.xml</loc>\n    <lastmod>%s</lastmod>\n  </sitemap>\n" % (SITE, TODAY)
        wr("sitemap-index.xml", idx.replace("</sitemapindex>", entry + "</sitemapindex>"))
    rb = rd("robots.txt")
    line = "Sitemap: %ssitemap-langues-legal.xml" % SITE
    if line not in rb:
        wr("robots.txt", rb.rstrip("\n") + "\n" + line + "\n")


def main():
    D = i18n_dict()
    fr_src = {p: rd(p + ".html") for p in PAGES}
    n = 0
    for lang in LANGS:
        home = rd(os.path.join(lang, "index.html"))
        for page in PAGES:
            out = build_apropos(lang, fr_src[page], D, home) if page == "a-propos" else build_simple(lang, page, fr_src[page])
            wr(os.path.join(lang, page + ".html"), out)
            n += 1
    for page in PAGES:
        s = update_fr(page, fr_src[page])
        if s != fr_src[page]:
            wr(page + ".html", s)
    print(n, "pages générées")
    update_lang_footers()
    sitemap()


if __name__ == "__main__":
    main()
