/* FootLive Pro - noms de clubs en arabe (pages /ar/). v2 : traduction sur TOUTES les pages (accueil, compétitions, classements, programme TV, sélections, matchs du jour...). Remplace seulement le texte exact d'un nom de club ; tout nom absent reste inchangé. Les données internes (favoris, vidéos, liens) ne sont pas modifiées : seul l'affichage change. */
(function(){
if((document.documentElement.lang||"").slice(0,2)!=="ar")return;
/* Page « مباريات اليوم » : badge « مباشر » détaché de la minute. */
var ST=document.createElement("style");
ST.textContent="html[dir=rtl] .mm .mt small{margin-top:4px;unicode-bidi:plaintext}html[dir=rtl] .mm .mt .bd{margin-left:3px;margin-right:3px}";
document.head.appendChild(ST);
var T={
"1. FC Heidenheim 1846":"هايدنهايم",
"ABB":"إيه بي بي",
"AC Horsens":"هورسنس",
"AEK Athens":"إيه إي كيه أثينا",
"AFC Fylde":"فيلدي",
"ASKO Kara":"أسكو كارا",
"Académico de Viseu":"أكاديميكو فيزو",
"Adelaide United FC":"أديلايد يونايتد",
"Albacete":"ألباسيتي",
"Always Ready":"أولويز ريدي",
"América de Cali":"أمريكا دي كالي",
"Aris":"أريس",
"Arsenal Sarandi":"أرسنال ساراندي",
"Associação Black Bulls":"بلاك بولز",
"Asteras Tripoli":"أستيراس تريبوليس",
"Atlanta":"أتلانتا",
"Atlético Bucaramanga":"أتلتيكو بوكارامانغا",
"Atlético Madrid":"أتلتيكو مدريد",
"Austria Lustenau":"أوستريا لوستيناو",
"Austria Vienna":"أوستريا فيينا",
"Barcelona SC":"برشلونة غواياكيل",
"Barnet":"بارنت",
"Blackpool":"بلاكبول",
"Bolívar":"بوليفار",
"Brøndby IF":"بروندبي",
"CD FAS":"فاس",
"Canada":"كندا",
"Catanzaro":"كاتانزارو",
"Charlotte FC":"شارلوت",
"Chennaiyin FC":"تشيناييان",
"Churchill Brothers":"تشرشل براذرز",
"Club Sportif Sfaxien":"النادي الصفاقسي",
"Cobresal":"كوبريسال",
"Colo Colo":"كولو كولو",
"Colombe Sportiv Du Dja Et Lobo":"كولومب سبورتيف دو جا إي لوبو",
"Columbus Crew":"كولومبوس كرو",
"Coquimbo Unido":"كوكيمبو يونيدو",
"Cornell":"كورنيل",
"Crewe Alexandra":"كرو ألكسندرا",
"Cruz Azul":"كروز أزول",
"Delfín":"دلفين",
"Deportivo Armenio":"ديبورتيفو أرمينيو",
"Deportivo Cali":"ديبورتيفو كالي",
"Deportivo Cuenca":"ديبورتيفو كوينكا",
"Deportivo Madryn":"ديبورتيفو مادرين",
"Deportivo Mixco":"ديبورتيفو ميكسكو",
"Deportivo San Pedro":"ديبورتيفو سان بيدرو",
"Dinamo Moscow":"دينامو موسكو",
"Empoli":"إمبولي",
"Esperance Sportive de Tunis":"الترجي الرياضي التونسي",
"Estrela":"إستريلا",
"F.C. København":"كوبنهاغن",
"FC Den Bosch":"دين بوش",
"FC Eindhoven":"آيندهوفن إف سي",
"FC Emmen":"إيمن",
"FC Famalicao":"فاماليكاو",
"FC Midtjylland":"ميتييلاند",
"FC Motagua":"موتاغوا",
"FC Nordsjælland":"نوردشيلاند",
"FC Nouadhibou":"نواذيبو",
"FC Volendam":"فولندام",
"Fagiano Okayama":"فاجيانو أوكاياما",
"Fakel Voronezh":"فاكل فورونيج",
"Fredrikstad":"فريدريكستاد",
"GV San José":"خي في سان خوسيه",
"Genclerbirligi":"غنجلربيرليغي",
"Guabirá":"غواباريه",
"Hamarkameratene":"هامركاميراتيني",
"Hellas Verona":"هيلاس فيرونا",
"Heracles Almelo":"هيراكليس ألميلو",
"Horoya":"هورويا",
"IK Start":"ستارت",
"Internacional Santa Tecla":"إنترناسيونال سانتا تيكلا",
"Iraklis":"إيراكليس",
"Isidro Metapán":"إيسيدرو ميتابان",
"Jamaica":"جامايكا",
"Jong Ajax":"يونغ أياكس",
"KFUM Oslo":"كيه إف يو إم أوسلو",
"Kalamata":"كالاماتا",
"Kansas":"كانساس",
"Kansas City":"كانساس سيتي",
"Kashiwa Reysol":"كاشيوا ريسول",
"Kerala Blasters FC":"كيرالا بلاسترز",
"Kifisia":"كيفيسيا",
"Kongsvinger":"كونغسفينغر",
"Krasnodar":"كراسنودار",
"Kristiansund BK":"كريستيانسوند",
"Levadiakos":"ليفادياكوس",
"Lillestrom":"ليلستروم",
"Luis Ángel Firpo":"لويس أنخيل فيربو",
"Luton Town":"لوتون تاون",
"Lyngby Boldklub":"لينغبي",
"Macará":"ماكارا",
"Marshall":"مارشال",
"Melbourne Victory":"ملبورن فيكتوري",
"Millonarios":"ميلوناريوس",
"New England Revolution":"نيو إنغلاند ريفوليوشن",
"NorthEast United FC":"نورث إيست يونايتد",
"Notre Dame":"نوتردام",
"O'Higgins":"أوهيغينز",
"OFI Crete":"أو إف آي كريت",
"Odense Boldklub":"أودنسه",
"Orense":"أورينسي",
"PAOK":"باوك",
"Palermo":"باليرمو",
"Palmeiras":"بالميراس",
"Panathinaikos":"باناثينايكوس",
"Petro de Luanda":"بترو لواندا",
"Plymouth Argyle":"بليموث أرغايل",
"Plymouth Parkway":"بليموث باركواي",
"Preston North End":"بريستون نورث إند",
"Purdue":"بيردو",
"Pyramids FC":"بيراميدز",
"RC Celta Fortuna":"سيلتا فورتونا",
"Richards Bay FC":"ريتشاردز باي",
"Roda JC Kerkrade":"رودا كيركرادي",
"Rostov":"روستوف",
"Rubin Kazan":"روبين كازان",
"Réal Bamako":"ريال باماكو",
"SC Cambuur":"كامبور",
"SK Brann":"برون",
"SK Sturm Graz":"شتورم غراتس",
"SV Darmstadt 98":"دارمشتات",
"SV Elversberg":"إلفرسبيرغ",
"SV Josko Ried":"ريد",
"Salisbury FC":"سالزبري",
"Samsunspor":"سامسون سبور",
"Sandefjord":"ساندفيورد",
"Sanfrecce Hiroshima":"سانفريتشي هيروشيما",
"Sarpsborg FK":"ساربسبورغ",
"Silkeborg IF":"سيلكيبورغ",
"Simba SC":"سيمبا",
"Spartak Moscow":"سبارتاك موسكو",
"Stabaek":"ستابايك",
"Sydney FC":"سيدني",
"TS Galaxy FC":"تي إس غالاكسي",
"Trabzonspor":"طرابزون سبور",
"Tromso":"ترومسو",
"Técnico Universitario":"تيكنيكو أونيفرسيتاريو",
"UCLA":"يو سي إل إيه",
"UPNFM":"يو بي إن إف إم",
"US Avellino":"أفيلينو",
"USM Alger":"اتحاد العاصمة",
"Universidad Católica":"يونيفرسيداد كاتوليكا",
"Universidad de Chile":"يونيفرسيداد دي تشيلي",
"Universidad de Concepción":"يونيفرسيداد دي كونسبسيون",
"Unión La Calera":"يونيون لا كاليرا",
"Varbergs BoIS FC":"فاربيرغ",
"VfB Stuttgart":"شتوتغارت",
"Virtus Entella":"فيرتوس إنتيلا",
"Vissel Kobe":"فيسيل كوبي",
"Vitória de Guimaraes":"فيتوريا غيماريش",
"Volos NFC":"فولوس",
"WSG Swarovski Tirol":"سواروفسكي تيرول",
"Wake Forest":"ويك فورست",
"Wellington Phoenix":"ويلينغتون فينيكس",
"Wiliete SC":"ويليتي",
"Wolfsberger":"فولفسبيرغر",
"Örgryte IS":"أوريغريته",
"Baylor":"بايلور",
"CD Estrella Roja":"إستريا روخا",
"CD Guastatoya":"غواستاتويا",
"CD Primeiro de Agosto":"بريميرو دي أغوستو",
"Camioneros":"كاميونيروس",
"Carolina Ascent FC":"كارولاينا أسنت",
"DC Power FC":"دي سي باور",
"Duke":"ديوك",
"Dukla Prague II":"دوكلا براغ الثاني",
"Everton CD":"إيفرتون التشيلي",
"FC Sellier & Bellot Vla'im":"فلاشيم",
"Independiente Petrolero":"إنديبندينتي بتروليرو",
"Indiana":"إنديانا",
"Inter Kashi":"إنتر كاشي",
"Kruger United":"كروغر يونايتد",
"Lexington SC":"ليكسينغتون",
"Manta F.C.":"مانتا",
"Milford FC":"ميلفورد",
"Mushuc Runa":"موشوك رونا",
"Nacional Asunción":"ناسيونال أسونسيون",
"Oregon State":"ولاية أوريغون",
"Oriente Petrolero":"أورينتي بتروليرو",
"Perth Glory FC":"بيرث غلوري",
"Polokwane City FC":"بولوكواني سيتي",
"Punjab FC":"البنجاب",
"Real España":"ريال إسبانيا",
"Real Oruro":"ريال أورورو",
"Real Tomayapo":"ريال تومايابو",
"Red Arrows":"ريد أروز",
"Red Star FC 93":"ريد ستار",
"SMU":"جامعة ساذرن ميثوديست",
"South Carolina":"ساوث كارولاينا",
"Sport Huancayo":"سبورت هوانكايو",
"Sporting Jax":"سبورتينغ جاكس",
"Sportivo Ameliano":"سبورتيفو أميليانو",
"Sportivo San Lorenzo":"سبورتيفو سان لورينزو",
"Sportivo Trinidense":"سبورتيفو ترينيدينسي",
"Stanford":"ستانفورد",
"Stenhousemuir":"ستينهاوسموير",
"Talleres de Remedios":"تاييريس دي ريميديوس",
"Universidad Católica (Quito)":"الجامعة الكاثوليكية (كيتو)",
"Universitario de Vinto":"أونيفرسيتاريو دي فينتو",
"Vanderbilt":"فاندربيلت",
"Vantaan Jalkapalloseura":"فانتان",
"Wealdstone":"ويلدستون",
"Wimborne Town":"ويمبورن تاون",
"Worthing":"ورذينغ",
"Xelajú MC":"شيلاخو",
"Ñublense":"نيوبلينسي",
"Belgium":"بلجيكا",
"Bolivia":"بوليفيا",
"Egypt":"مصر",
"Honduras":"هندوراس",
"China PR":"الصين",
"Angola":"أنغولا",
"Guatemala":"غواتيمالا",
"Dublin":"دبلن",
"Qatar":"قطر",
"1. FC Köln":"كولن",
"1. FC Magdeburg":"ماغدبورغ",
"AC Milan":"ميلان",
"ADO Den Haag":"دين هاخ",
"AFC Bournemouth":"بورنموث",
"AJ Auxerre":"أوكسير",
"AS FAR":"الجيش الملكي",
"AS Monaco":"موناكو",
"AS Roma":"روما",
"AZ Alkmaar":"ألكمار",
"Agadir":"حسنية أغادير",
"Ajax Amsterdam":"أياكس",
"Al Ahly":"الأهلي",
"Al Hilal":"الهلال",
"Al Ittihad":"الاتحاد",
"Al Nassr":"النصر",
"Alaves":"ديبورتيفو ألافيس",
"Almeria":"ألميريا",
"Almería":"ألميريا",
"Alverca":"ألفيركا",
"América":"أمريكا",
"Anderlecht":"أندرلخت",
"Angers":"أنجيه",
"Antwerp":"أنتويرب",
"Arezzo":"أريتسو",
"Arminia Bielefeld":"أرمينيا بيليفيلد",
"Arouca":"آروكا",
"Arsenal":"آرسنال",
"Aston Villa":"أستون فيلا",
"Atalanta":"أتالانتا",
"Athletic Bilbao":"أتلتيك بيلباو",
"Athletic Club":"أتلتيك بيلباو",
"Athletico-PR":"أتلتيكو باراناينسي",
"Atlas":"أطلس",
"Atletico":"أتلتيكو مدريد",
"Atletico Madrid":"أتلتيكو مدريد",
"Atlético-MG":"أتلتيكو مينيرو",
"Augsburg":"أوجسبورج",
"Auxerre":"أوكسير",
"Avispa Fukuoka":"أفيسبا فوكوكا",
"Bahia":"باهيا",
"Barcelona":"برشلونة",
"Barracas Central":"باراكاس سنترال",
"Bayer Leverkusen":"باير ليفركوزن",
"Bayern":"بايرن ميونخ",
"Bayern Munich":"بايرن ميونخ",
"Bayern München":"بايرن ميونخ",
"Benfica":"بنفيكا",
"Berkane":"نهضة بركان",
"Besiktas":"بشكتاش",
"Betis":"ريال بيتيس",
"Beşiktaş":"بشكتاش",
"Boavista":"بوافيستا",
"Bologna":"بولونيا",
"Borussia Dortmund":"بوروسيا دورتموند",
"Borussia Monchengladbach":"بوروسيا مونشنجلادباخ",
"Borussia Mönchengladbach":"بوروسيا مونشنجلادباخ",
"Botafogo":"بوتافوجو",
"Bournemouth":"بورنموث",
"Braga":"سبورتنج براجا",
"Bremen":"فيردر بريمن",
"Brentford":"برينتفورد",
"Brest":"بريست",
"Brighton":"برايتون",
"Brighton & Hove Albion":"برايتون",
"Burnley":"بيرنلي",
"CAYB":"النادي المكناسي",
"Cadiz":"قادش",
"Cagliari":"كالياري",
"Cardiff City":"كارديف سيتي",
"Casa Pia":"كاسا بيا",
"Castellón":"كاستيلون",
"Celta":"سيلتا فيجو",
"Celta Vigo":"سيلتا فيجو",
"Celtic":"سيلتيك",
"Ceuta":"سبتة",
"Chabab Mohammedia":"شباب المحمدية",
"Chelsea":"تشيلسي",
"Club Brugge":"كلوب بروج",
"Cologne":"كولن",
"Como":"كومو",
"Corinthians":"كورينثيانز",
"Coritiba":"كوريتيبا",
"Coventry":"كوفينتري سيتي",
"Cremonese":"كريمونيزي",
"Crystal Palace":"كريستال بالاس",
"Cádiz":"قادش",
"Córdoba":"قرطبة",
"Deportivo":"ديبورتيفو لاكورنيا",
"Deportivo La Coruna":"ديبورتيفو لاكورنيا",
"Difaa El Jadidi":"الدفاع الحسني الجديدي",
"Dinamo Zagreb":"دينامو زغرب",
"Dortmund":"بوروسيا دورتموند",
"Eintracht Frankfurt":"آينتراخت فرانكفورت",
"Elche":"إلتشي",
"Elversberg":"إيلفيرسبيرج",
"Energie Cottbus":"إنرجي كوتبوس",
"Erzurum BB":"إرزوروم",
"Espanyol":"إسبانيول",
"Estoril":"إستوريل",
"Estrela Amadora":"إستريلا أمادورا",
"Everton":"إيفرتون",
"Excelsior":"إكسلسيور",
"Eyupspor":"أيوب سبور",
"FAR Rabat":"الجيش الملكي",
"FC Augsburg":"أوغسبورغ",
"FC Bayern München":"بايرن ميونخ",
"FC Cincinnati":"سينسيناتي",
"FC Dallas":"دالاس",
"FC Groningen":"خرونينخن",
"FC Koln":"كولن",
"FC Porto":"بورتو",
"FC Tokyo":"إف سي طوكيو",
"FC Twente":"تفينتي",
"FC Utrecht":"أوتريخت",
"FUS Rabat":"الفتح الرباطي",
"Famalicao":"فاماليكاو",
"Farense":"فارنسي",
"Fath Union Sport":"الفتح الرباطي",
"Fenerbahce":"فنربخشة",
"Feyenoord":"فينورد",
"Feyenoord Rotterdam":"فينورد",
"Fiorentina":"فيورنتينا",
"Flamengo":"فلامنجو",
"Fortuna Sittard":"فورتونا سيتارد",
"Frankfurt":"آينتراخت فرانكفورت",
"Freiburg":"فرايبورج",
"Frosinone":"فروسينوني",
"Fulham":"فولهام",
"Galatasaray":"غلطة سراي",
"Gamba Osaka":"غامبا أوساكا",
"Genoa":"جنوى",
"Getafe":"خيتافي",
"Gil Vicente":"جيل فيسنتي",
"Girona":"جيرونا",
"Gladbach":"بوروسيا مونشنجلادباخ",
"Go Ahead Eagles":"جو أهيد إيغلز",
"Granada":"غرناطة",
"Groningen":"خرونينخن",
"Grêmio":"جريميو",
"Guimaraes":"فيتوريا جيماريش",
"Hamburg":"هامبورج",
"Hamburger SV":"هامبورج",
"Hannover 96":"هانوفر",
"Hassania Agadir":"حسنية أغادير",
"Havre":"لوهافر",
"Heerenveen":"هيرنفين",
"Heidenheim":"هايدنهايم",
"Hertha Berlin":"هيرتا برلين",
"Hoffenheim":"هوفنهايم",
"Hull City":"هال سيتي",
"IR Tanger":"اتحاد طنجة",
"Independiente":"إندبندينتي",
"Instituto (Córdoba)":"إنستيتوتو (كوردوبا)",
"Inter":"إنتر",
"Inter Milan":"إنتر",
"Internacional":"إنترناسيونال",
"Internazionale":"إنتر",
"Ipswich":"إبسويتش تاون",
"Istanbul Basaksehir":"إسطنبول باشاك شهير",
"Ittihad Tanger":"اتحاد طنجة",
"Juventus":"يوفنتوس",
"KAA Gent":"خنت",
"KACM":"الكوكب الرياضي المراكشي",
"Kawasaki Frontale":"كاواساكي فرونتالي",
"Kawkab Marrakech":"الكوكب الرياضي المراكشي",
"Kocaelispor":"كوجالي سبور",
"Koln":"كولن",
"LAFC":"لوس أنجلوس إف سي",
"Las Palmas":"لاس بالماس",
"Lazio":"لاتسيو",
"Le Havre":"لوهافر",
"Le Mans":"لومان",
"Lecce":"ليتشي",
"Leeds":"ليدز يونايتد",
"Leeds United":"ليدز يونايتد",
"Leganes":"ليجانيس",
"Leicester":"ليستر سيتي",
"Leipzig":"لايبزيج",
"Lens":"لانس",
"Levante":"ليفانتي",
"Leverkusen":"باير ليفركوزن",
"Lille":"ليل",
"Liverpool":"ليفربول",
"Lorient":"لوريان",
"Lyon":"ليون",
"MAS Fes":"المغرب الفاسي",
"MAS Fez":"المغرب الفاسي",
"MAT":"المغرب التطواني",
"Machida Zelvia":"ماتشيدا زيلفيا",
"Maghreb Fez":"المغرب الفاسي",
"Maghreb de Fès":"المغرب الفاسي",
"Maghrib Fes":"المغرب الفاسي",
"Mainz":"ماينتس",
"Malaga":"مالاجا",
"Mallorca":"مايوركا",
"Man City":"مانشستر سيتي",
"Man United":"مانشستر يونايتد",
"Manchester City":"مانشستر سيتي",
"Manchester United":"مانشستر يونايتد",
"Mantova":"مانتوفا",
"Marseille":"مارسيليا",
"Meknes":"النادي المكناسي",
"Metz":"ميتز",
"Milan":"ميلان",
"Mirassol":"ميراسول",
"Mito Hollyhock":"ميتو هوليهوك",
"Modena":"مودينا",
"Moghreb Tetouan":"المغرب التطواني",
"Mohammedia":"شباب المحمدية",
"Monaco":"موناكو",
"Monchengladbach":"بوروسيا مونشنجلادباخ",
"Monterrey":"مونتيري",
"Montpellier":"مونبلييه",
"Monza":"مونزا",
"Moreirense":"مورييرينسي",
"NAC Breda":"بريدا",
"NEC Nijmegen":"نايميخن",
"Nacional":"ناسيونال",
"Nagoya Grampus":"ناغويا غرامبوس",
"Nantes":"نانت",
"Napoli":"نابولي",
"Nashville SC":"ناشفيل",
"Newcastle":"نيوكاسل يونايتد",
"Newcastle United":"نيوكاسل يونايتد",
"Nice":"نيس",
"Nottingham Forest":"نوتنجهام فوريست",
"Nottm Forest":"نوتنجهام فوريست",
"Olympiacos":"أولمبياكوس",
"Olympique Khouribga":"أولمبيك خريبكة",
"Olympique Lyonnais":"ليون",
"Olympique Marseille":"مارسيليا",
"Olympique Safi":"أولمبيك آسفي",
"Osasuna":"أوساسونا",
"Oviedo":"ريال أوفييدو",
"PEC Zwolle":"زفولا",
"PSG":"باريس سان جيرمان",
"PSV":"آيندهوفن",
"PSV Eindhoven":"آيندهوفن",
"Paderborn":"باديربورن",
"Padova":"بادوفا",
"Paris FC":"باريس",
"Paris Saint-Germain":"باريس سان جيرمان",
"Parma":"بارما",
"Pauli":"سانت باولي",
"Pisa":"بيزا",
"Portland Timbers":"بورتلاند تيمبرز",
"Porto":"بورتو",
"RB Leipzig":"لايبزيج",
"RS Berkane":"نهضة بركان",
"Rabat":"الفتح الرباطي",
"Racing":"راسينج سانتاندير",
"Racing Genk":"جينك",
"Racing Santander":"راسينج سانتاندير",
"Raja":"الرجاء الرياضي",
"Raja CA":"الرجاء الرياضي",
"Raja Casablanca":"الرجاء الرياضي",
"Rangers":"رينجرز",
"Rayo Vallecano":"رايو فاليكانو",
"Real Betis":"ريال بيتيس",
"Real Madrid":"ريال مدريد",
"Real Oviedo":"ريال أوفييدو",
"Real Sociedad":"ريال سوسييداد",
"Real Valladolid":"ريال بلد الوليد",
"Red Bull Bragantino":"ريد بول براغانتينو",
"Red Bull Salzburg":"ريد بول سالزبورغ",
"Reims":"ريمس",
"Renaissance Berkane":"نهضة بركان",
"Rennes":"رين",
"Rio Ave":"ريو آفي",
"River Plate":"ريفر بليت",
"Roma":"روما",
"Rosario Central":"روزاريو سنترال",
"SC Freiburg":"فرايبورغ",
"Saint-Etienne":"سانت إتيان",
"Sampdoria":"سامبدوريا",
"Santa Clara":"سانتا كلارا",
"Santos":"سانتوس",
"Sassuolo":"ساسولو",
"Schalke 04":"شالكه",
"Sevilla":"إشبيلية",
"Shakhtar Donetsk":"شاختار دونيتسك",
"Sint-Truidense":"سينت تروضن",
"Sochaux":"سوشو",
"Southampton":"ساوثهامبتون",
"SpVgg Greuther Fürth":"غرويتر فورت",
"Sparta Rotterdam":"سبارتا روتردام",
"Sporting":"سبورتنج لشبونة",
"Sporting CP":"سبورتنج لشبونة",
"Sporting Gijón":"سبورتينغ خيخون",
"St. Louis CITY SC":"سانت لويس سيتي",
"St. Pauli":"سانت باولي",
"Stade Brestois":"بريست",
"Stade Rennais":"رين",
"Standard Liege":"ستاندرد لييج",
"Strasbourg":"ستراسبورج",
"Stuttgart":"شتوتجارت",
"Sudtirol":"سود تيرول",
"Sunderland":"سندرلاند",
"Swansea City":"سوانزي سيتي",
"TSG Hoffenheim":"هوفنهايم",
"TSV Eintracht Braunschweig":"أينتراخت براونشفايغ",
"Telstar":"تيلستار",
"Tetouan":"المغرب التطواني",
"Tiznit":"أمل تيزنيت",
"Tokyo Verdy 1969":"طوكيو فيردي",
"Toluca":"تولوكا",
"Tondela":"تونديلا",
"Torino":"تورينو",
"Tottenham":"توتنهام هوتسبير",
"Tottenham Hotspur":"توتنهام هوتسبير",
"Touarga":"إتحاد تواركة",
"Toulouse":"تولوز",
"Troyes":"تروا",
"Tuwarqa":"إتحاد تواركة",
"Twente":"تفينتي",
"Udinese":"أودينيزي",
"Union Berlin":"يونيون برلين",
"Union St.-Gilloise":"يونيون سان جيلواز",
"Union Touarga":"إتحاد تواركة",
"Utrecht":"أوتريخت",
"V-Varen Nagasaki":"في فارين ناغازاكي",
"Valencia":"فالنسيا",
"Vasco da Gama":"فاسكو دا غاما",
"Venezia":"فينيسيا",
"Verona":"هيلاس فيرونا",
"VfL Wolfsburg":"فولفسبورغ",
"Villarreal":"فياريال",
"Viseu":"فيسيو",
"Vitoria Guimaraes":"فيتوريا جيماريش",
"Vitória":"فيتوريا",
"Volendam":"فولندام",
"Vélez Sarsfield":"فيليز سارسفيلد",
"Werder Bremen":"فيردر بريمن",
"West Ham":"وست هام يونايتد",
"Willem II":"فيليم الثاني",
"Wolfsburg":"فولفسبورج",
"Wolverhampton":"وولفرهامبتون",
"Wolves":"وولفرهامبتون",
"Wydad":"الوداد الرياضي",
"Wydad AC":"الوداد الرياضي",
"Wydad Casablanca":"الوداد الرياضي",
"Yokohama F. Marinos":"يوكوهاما إف مارينوس",
"Zamalek":"الزمالك",
"Çorum FK":"تشوروم",
"1. FC Nürnberg":"نورنبرغ",
"1. FC Union Berlin":"يونيون برلين",
"2 de Mayo":"2 دي مايو",
"AFC Hornchurch":"هورنشيرش",
"AGF":"آرهوس",
"AS Maniema Union":"مانييما يونيون",
"AS Nancy Lorraine":"نانسي",
"Aalesund":"أوليسوند",
"Aberdeen":"أبردين",
"Akhmat Grozny":"أحمد غروزني",
"Akron Tolyatti":"أكرون تولياتي",
"Al Ahli":"الأهلي",
"Al Ahli Tripoli":"الأهلي طرابلس",
"Al Faisaly":"الفيصلي",
"Al Fateh":"الفتح",
"Al Fayha":"الفيحاء",
"Al Hazem":"الحزم",
"Al Hilal Omdurman":"الهلال أم درمان",
"Al Khaleej":"الخليج",
"Al Kholood":"الخلود",
"Al Qadsiah":"القادسية",
"Al Riyadh":"الرياض",
"Alanyaspor":"ألانيا سبور",
"Alavés":"ديبورتيفو ألافيس",
"Aldershot Town":"ألدرشوت",
"Almere City":"ألميري سيتي",
"Altrincham":"ألترينتشام",
"AmaZulu":"أمازولو",
"Amed SFK":"آمد سبور",
"Annecy":"أنسي",
"Arbroath":"أربروث",
"Ascoli":"أسكولي",
"Aucas":"أوكاس",
"Audax Italiano":"أوداكس إيطاليانو",
"Aurora":"أورورا",
"Ayr United":"آير يونايتد",
"Azam FC":"عزام",
"Barnsley":"بارنسلي",
"Barrow":"بارو",
"Benevento":"بينيفنتو",
"Bengaluru FC":"بنغالورو",
"Birmingham City":"برمنغهام سيتي",
"Blackburn Rovers":"بلاكبيرن روفرز",
"Bodo/Glimt":"بودو غليمت",
"Bolton Wanderers":"بولتون",
"Boston United":"بوسطن يونايتد",
"Boulogne":"بولون",
"Bradford City":"برادفورد سيتي",
"Bristol City":"بريستول سيتي",
"Bristol Rovers":"بريستول روفرز",
"Burton Albion":"بيرتون ألبيون",
"C.D. Nacional":"ناسيونال ماديرا",
"CD Sabadell":"ساباديل",
"CR Belouizdad":"شباب بلوزداد",
"CSKA Moscow":"سيسكا موسكو",
"Carabobo":"كارابوبو",
"Carlisle United":"كارلايل يونايتد",
"Carrarese":"كاراريزي",
"Caykur Rizespor":"ريزه سبور",
"Cerezo Osaka":"سيريزو أوساكا",
"Cesena":"تشيزينا",
"Charlton Athletic":"تشارلتون أتلتيك",
"Cheltenham Town":"تشيلتنهام",
"Chesterfield":"تشسترفيلد",
"Chippa United":"تشيبا يونايتد",
"Clermont Foot":"كليرمون",
"Club Africain":"النادي الإفريقي",
"Club Olimpia":"أولمبيا",
"Colchester United":"كولشيستر يونايتد",
"Coventry City":"كوفنتري سيتي",
"Crawley Town":"كراولي تاون",
"Deportes Concepcion":"ديبورتيس كونسيبسيون",
"Deportes Limache":"ديبورتيس ليماتشي",
"Deportivo Táchira":"ديبورتيفو تاتشيرا",
"Derby County":"ديربي كاونتي",
"Dijon FCO":"ديجون",
"Dover Athletic":"دوفر أتلتيك",
"Dundee":"دندي",
"Dundee United":"دندي يونايتد",
"Dunfermline Athletic":"دنفرملاين",
"Dunkerque":"دونكيرك",
"Durban City":"ديربان سيتي",
"Dynamo Dresden":"دينامو دريسدن",
"Dynamo Makhachkala":"دينامو محج قلعة",
"East Bengal FC":"إيست بنغال",
"Eastleigh":"إيستلي",
"Eibar":"إيبار",
"Eldense":"إلدينسي",
"Exeter City":"إكستر سيتي",
"FC Andorra":"أندورا",
"FC Baltika Kaliningrad":"بالتيكا كالينينغراد",
"FC Cologne":"كولن",
"FC Dordrecht":"دوردريخت",
"FC GOA":"غوا",
"FC Haka":"هاكا",
"Falkirk":"فالكيرك",
"Forest Green Rovers":"فورست غرين",
"Gateshead":"غيتسهيد",
"Gaziantep FK":"غازي عنتاب",
"Gazovik Orenburg":"أورينبورغ",
"Golden Arrows":"غولدن أروز",
"Grazer AK":"غراتسر",
"Greenock Morton":"غرينوك مورتون",
"Grenoble":"غرونوبل",
"Grimsby Town":"غريمسبي تاون",
"Guadalajara":"غوادالاخارا",
"Guaraní":"غواراني",
"Guingamp":"غانغون",
"Hamburg SV":"هامبورغ",
"Harrogate Town":"هاروغيت تاون",
"Hartlepool United":"هارتلبول",
"Heart of Midlothian":"هارتس",
"Helmond Sport":"هيلموند سبورت",
"Holstein Kiel":"هولشتاين كيل",
"Huachipato":"هواتشيباتو",
"Independiente del Valle":"إنديبندينتي ديل فالي",
"Inverness Caledonian Thistle":"إنفرنيس",
"Ipswich Town":"إيبسويتش تاون",
"JEF United Ichihara-Chiba":"جيف يونايتد",
"Jong AZ":"رديف ألكمار",
"Jong FC Utrecht":"رديف أوتريخت",
"Juve Stabia":"يوفي ستابيا",
"Kaiserslautern":"كايزرسلاوترن",
"Kaizer Chiefs":"كايزر تشيفز",
"Karlsruher SC":"كارلسروه",
"Kashima Antlers":"كاشيما أنتلرز",
"Kidderminster Harriers":"كيدرمينستر",
"Kilmarnock":"كيلمارنوك",
"Konyaspor":"قونيا سبور",
"Krylia Sovetov":"كريليا سوفيتوف",
"Kyoto Sanga":"كيوتو سانغا",
"LASK Linz":"لاسك لينز",
"La Serena":"لا سيرينا",
"Le Havre AC":"لوهافر",
"Leganés":"ليغانيس",
"Leicester City":"ليستر سيتي",
"Leyton Orient":"ليتون أورينت",
"Libertad":"ليبرتاد",
"Liga de Quito":"ليغا دي كيتو",
"Lincoln City":"لينكولن سيتي",
"Livingston":"ليفينغستون",
"Lokomotiv Moscow":"لوكوموتيف موسكو",
"MC Alger":"مولودية الجزائر",
"MVV Maastricht":"ماستريخت",
"Maghreb As De Fès":"المغرب الفاسي",
"Mamelodi Sundowns":"ماميلودي صن داونز",
"Mansfield Town":"مانسفيلد تاون",
"Maritimo":"ماريتيمو",
"Marumo Gallants":"مارومو غالانتس",
"Middlesbrough":"ميدلزبره",
"Millwall":"ميلوول",
"Milton Keynes Dons":"إم كيه دونز",
"Mohun Bagan Super Giant":"موهون باغان",
"Molde":"مولده",
"Motherwell":"ماذرويل",
"Mumbai City FC":"مومباي سيتي",
"Neom SC":"نيوم",
"Newport County":"نيوبورت كاونتي",
"Norwich City":"نورويتش سيتي",
"Odisha FC":"أوديشا",
"Oldham Athletic":"أولدهام",
"Orlando Pirates":"أورلاندو بايرتس",
"Oxford United":"أكسفورد يونايتد",
"Palestino":"بالستينو",
"Partick Thistle":"بارتيك ثيسل",
"Pau":"بو",
"Peterborough United":"بيتربره يونايتد",
"Peñarol":"بينارول",
"Port Vale":"بورت فايل",
"Portsmouth":"بورتسموث",
"Queen's Park":"كوينز بارك",
"Queens Park Rangers":"كوينز بارك رينجرز",
"RB Salzburg":"ريد بول سالزبورغ",
"RKC Waalwijk":"فالفيك",
"RSB Berkane":"نهضة بركان",
"Raith Rovers":"رايث روفرز",
"Randers FC":"راندرس",
"Rapid Vienna":"رابيد فيينا",
"Reading":"ريدينغ",
"Real Sociedad II":"ريال سوسيداد ب",
"Rochdale":"روتشديل",
"Rodina Moscow":"رودينا موسكو",
"Rosenborg":"روزنبورغ",
"Rotherham United":"روثرهام",
"SC Paderborn 07":"بادربورن",
"SC Rheindorf Altach":"ألتاخ",
"Saint-Étienne":"سانت إتيان",
"Salford City":"سالفورد سيتي",
"Sekhukhune United FC":"سيخوخوني يونايتد",
"Sheffield United":"شيفيلد يونايتد",
"Shimizu S-Pulse":"شيميزو",
"Shrewsbury Town":"شروزبري تاون",
"Singida Black Stars":"سينغيدا بلاك ستارز",
"Solihull Moors":"سوليهل مورز",
"Southend United":"ساوثند يونايتد",
"St Johnstone":"سانت جونستون",
"St Mirren":"سانت ميرين",
"Stade Laval":"لافال",
"Stevenage":"ستيفنيج",
"Stockport County":"ستوكبورت",
"Stoke City":"ستوك سيتي",
"TOP Oss":"أوس",
"TSV Hartberg":"هارتبرغ",
"Tamworth":"تامورث",
"Tenerife":"تينيريفي",
"Tranmere Rovers":"ترانمير روفرز",
"Universitario":"أونيفرسيتاريو",
"Urawa Red Diamonds":"أوراوا ريد دايموندز",
"VVV-Venlo":"فينلو",
"VfL Bochum":"بوخوم",
"VfL Osnabruck":"أوسنابروك",
"Vicenza":"فيتشنزا",
"Viking FK":"فايكنغ",
"Vitesse":"فيتيس",
"Vålerenga":"فوليرينغا",
"Walsall":"والسال",
"Watford":"واتفورد",
"West Bromwich Albion":"وست بروميتش",
"West Ham United":"وست هام يونايتد",
"Western Sydney Wanderers FC":"ويسترن سيدني",
"Wigan Athletic":"ويغان أتلتيك",
"Woking":"ووكينغ",
"Wolverhampton Wanderers":"وولفرهامبتون",
"Wrexham":"ريكسهام",
"Wycombe Wanderers":"ويكومب",
"Yeovil Town":"يوفيل تاون",
"York City":"يورك سيتي",
"Young Africans":"يانغ أفريكانز",
"Zenit St Petersburg":"زينيت",
"Albania":"ألبانيا",
"Algeria":"الجزائر",
"Argentina":"الأرجنتين",
"Aruba":"أروبا",
"Austria":"النمسا",
"Azerbaijan":"أذربيجان",
"Bangladesh":"بنغلاديش",
"Brazil":"البرازيل",
"Cameroon":"الكاميرون",
"China":"الصين",
"Chinese Taipei":"تايبيه الصينية",
"Denmark":"الدنمارك",
"Ecuador":"الإكوادور",
"England":"إنجلترا",
"Finland":"فنلندا",
"France":"فرنسا",
"Germany":"ألمانيا",
"Ghana":"غانا",
"Gibraltar":"جبل طارق",
"Hong Kong":"هونغ كونغ",
"Iceland":"أيسلندا",
"Israel":"إسرائيل",
"Italy":"إيطاليا",
"Ivory Coast":"كوت ديفوار",
"Japan":"اليابان",
"Kenya":"كينيا",
"Malawi":"مالاوي",
"Malta":"مالطا",
"Mexico":"المكسيك",
"Moldova":"مولدوفا",
"Montenegro":"الجبل الأسود",
"Morocco":"المغرب",
"Myanmar":"ميانمار",
"Netherlands":"هولندا",
"New Zealand":"نيوزيلندا",
"Nigeria":"نيجيريا",
"Norway":"النرويج",
"Papua New Guinea":"بابوا غينيا الجديدة",
"Peru":"بيرو",
"Philippines":"الفلبين",
"Poland":"بولندا",
"Portugal":"البرتغال",
"Republic of Ireland":"أيرلندا",
"Russia":"روسيا",
"San Marino":"سان مارينو",
"Saudi Arabia":"السعودية",
"Scotland":"اسكتلندا",
"Senegal":"السنغال",
"Singapore":"سنغافورة",
"Slovenia":"سلوفينيا",
"South Africa":"جنوب أفريقيا",
"Spain":"إسبانيا",
"Suriname":"سورينام",
"Sweden":"السويد",
"Switzerland":"سويسرا",
"Tanzania":"تنزانيا",
"Thailand":"تايلاند",
"Tunisia":"تونس",
"Türkiye":"تركيا",
"Ukraine":"أوكرانيا",
"United States":"الولايات المتحدة",
"Uruguay":"الأوروغواي",
"Uzbekistan":"أوزبكستان",
"Venezuela":"فنزويلا",
"Wales":"ويلز",
"Zambia":"زامبيا",
"Colombia":"كولومبيا",
"Greece":"اليونان",
"Mali":"مالي",
"Serbia":"صربيا",
"Albania U17":"ألبانيا تحت 17",
"Algeria U17":"الجزائر تحت 17",
"Argentina U17":"الأرجنتين تحت 17",
"Aruba U17":"أروبا تحت 17",
"Austria U17":"النمسا تحت 17",
"Azerbaijan U17":"أذربيجان تحت 17",
"Bangladesh U17":"بنغلاديش تحت 17",
"Brazil U17":"البرازيل تحت 17",
"Cameroon U17":"الكاميرون تحت 17",
"China U17":"الصين تحت 17",
"Chinese Taipei U17":"تايبيه الصينية تحت 17",
"Denmark U17":"الدنمارك تحت 17",
"Ecuador U17":"الإكوادور تحت 17",
"England U17":"إنجلترا تحت 17",
"Finland U17":"فنلندا تحت 17",
"France U17":"فرنسا تحت 17",
"Germany U17":"ألمانيا تحت 17",
"Ghana U17":"غانا تحت 17",
"Gibraltar U17":"جبل طارق تحت 17",
"Hong Kong U17":"هونغ كونغ تحت 17",
"Iceland U17":"أيسلندا تحت 17",
"Israel U17":"إسرائيل تحت 17",
"Italy U17":"إيطاليا تحت 17",
"Ivory Coast U17":"كوت ديفوار تحت 17",
"Japan U17":"اليابان تحت 17",
"Kenya U17":"كينيا تحت 17",
"Malawi U17":"مالاوي تحت 17",
"Malta U17":"مالطا تحت 17",
"Mexico U17":"المكسيك تحت 17",
"Moldova U17":"مولدوفا تحت 17",
"Montenegro U17":"الجبل الأسود تحت 17",
"Morocco U17":"المغرب تحت 17",
"Myanmar U17":"ميانمار تحت 17",
"Netherlands U17":"هولندا تحت 17",
"New Zealand U17":"نيوزيلندا تحت 17",
"Nigeria U17":"نيجيريا تحت 17",
"Norway U17":"النرويج تحت 17",
"Papua New Guinea U17":"بابوا غينيا الجديدة تحت 17",
"Peru U17":"بيرو تحت 17",
"Philippines U17":"الفلبين تحت 17",
"Poland U17":"بولندا تحت 17",
"Portugal U17":"البرتغال تحت 17",
"Republic of Ireland U17":"أيرلندا تحت 17",
"Russia U17":"روسيا تحت 17",
"San Marino U17":"سان مارينو تحت 17",
"Saudi Arabia U17":"السعودية تحت 17",
"Scotland U17":"اسكتلندا تحت 17",
"Senegal U17":"السنغال تحت 17",
"Singapore U17":"سنغافورة تحت 17",
"Slovenia U17":"سلوفينيا تحت 17",
"South Africa U17":"جنوب أفريقيا تحت 17",
"Spain U17":"إسبانيا تحت 17",
"Suriname U17":"سورينام تحت 17",
"Sweden U17":"السويد تحت 17",
"Switzerland U17":"سويسرا تحت 17",
"Tanzania U17":"تنزانيا تحت 17",
"Thailand U17":"تايلاند تحت 17",
"Tunisia U17":"تونس تحت 17",
"Türkiye U17":"تركيا تحت 17",
"Ukraine U17":"أوكرانيا تحت 17",
"United States U17":"الولايات المتحدة تحت 17",
"Uruguay U17":"الأوروغواي تحت 17",
"Uzbekistan U17":"أوزبكستان تحت 17",
"Venezuela U17":"فنزويلا تحت 17",
"Wales U17":"ويلز تحت 17",
"Zambia U17":"زامبيا تحت 17",
"Colombia U17":"كولومبيا تحت 17",
"Greece U17":"اليونان تحت 17",
"Mali U17":"مالي تحت 17",
"Serbia U17":"صربيا تحت 17"
};
/* Noms complémentaires (extraits de la page matchs du jour) : n'écrasent jamais une entrée existante. */
var T2={"Chelsea":"تشيلسي","Liverpool":"ليفربول","AFC Bournemouth":"بورنموث","Hull City":"هال سيتي","Aston Villa":"أستون فيلا","Crystal Palace":"كريستال بالاس","Leeds United":"ليدز يونايتد","Ipswich Town":"إيبسويتش تاون","Manchester United":"مانشستر يونايتد","Coventry City":"كوفنتري سيتي","Nottingham Forest":"نوتنجهام فوريست","Brighton & Hove Albion":"برايتون","Brentford":"برينتفورد","Manchester City":"مانشستر سيتي","Racing Santander":"راسينج سانتاندير","Deportivo":"ديبورتيفو لاكورنيا","Rayo Vallecano":"رايو فاليكانو","Levante":"ليفانتي","Villarreal":"فياريال","Real Sociedad":"ريال سوسييداد","Barcelona":"برشلونة","Celta Vigo":"سيلتا فيجو","Monza":"مونزا","Como":"كومو","Frosinone":"فروسينوني","Internazionale":"إنتر","Napoli":"نابولي","Lecce":"ليتشي","1. FC Union Berlin":"يونيون برلين","Hamburg SV":"هامبورغ","Bayer Leverkusen":"باير ليفركوزن","Borussia Mönchengladbach":"بوروسيا مونشنجلادباخ","FC Augsburg":"أوغسبورغ","FC Cologne":"كولن","RB Leipzig":"لايبزيج","Mainz":"ماينتس","SC Freiburg":"فرايبورغ","TSG Hoffenheim":"هوفنهايم","Eintracht Frankfurt":"آينتراخت فرانكفورت","Werder Bremen":"فيردر بريمن","Lille":"ليل","AJ Auxerre":"أوكسير","AS Monaco":"موناكو","Angers":"أنجيه","Lens":"لانس","Le Havre AC":"لوهافر","Paris FC":"باريس","Le Mans":"لومان","Strasbourg":"ستراسبورج","Lorient":"لوريان","C.D. Nacional":"ناسيونال ماديرا","Benfica":"بنفيكا","Santa Clara":"سانتا كلارا","FC Porto":"بورتو","Braga":"سبورتنج براجا","Arouca":"آروكا","Willem II":"فيليم الثاني","Feyenoord Rotterdam":"فينورد","Sparta Rotterdam":"سبارتا روتردام","NEC Nijmegen":"نايميخن","AZ Alkmaar":"ألكمار","PSV Eindhoven":"آيندهوفن","Fortuna Sittard":"فورتونا سيتارد","PEC Zwolle":"زفولا","Konyaspor":"قونيا سبور","Gaziantep FK":"غازي عنتاب","Amed SFK":"آمد سبور","Alanyaspor":"ألانيا سبور","Istanbul Basaksehir":"إسطنبول باشاك شهير","Fenerbahce":"فنربخشة","JEF United Ichihara-Chiba":"جيف يونايتد","Kashima Antlers":"كاشيما أنتلرز","Tokyo Verdy 1969":"طوكيو فيردي","Kyoto Sanga":"كيوتو سانغا","Urawa Red Diamonds":"أوراوا ريد دايموندز","Nagoya Grampus":"ناغويا غرامبوس","Cerezo Osaka":"سيريزو أوساكا","Mito Hollyhock":"ميتو هوليهوك","V-Varen Nagasaki":"في فارين ناغازاكي","Shimizu S-Pulse":"شيميزو","Bolton Wanderers":"بولتون","Blackburn Rovers":"بلاكبيرن روفرز","Bristol City":"بريستول سيتي","Swansea City":"سوانزي سيتي","Middlesbrough":"ميدلزبره","Derby County":"ديربي كاونتي","Watford":"واتفورد","Millwall":"ميلوول","Cardiff City":"كارديف سيتي","Lincoln City":"لينكولن سيتي","Charlton Athletic":"تشارلتون أتلتيك","Birmingham City":"برمنغهام سيتي","Norwich City":"نورويتش سيتي","Wrexham":"ريكسهام","Portsmouth":"بورتسموث","West Bromwich Albion":"وست بروميتش","Stoke City":"ستوك سيتي","Queens Park Rangers":"كوينز بارك رينجرز","Wolverhampton Wanderers":"وولفرهامبتون","Southampton":"ساوثهامبتون","Dunkerque":"دونكيرك","Red Star FC 93":"ريد ستار","Saint-Étienne":"سانت إتيان","AS Nancy Lorraine":"نانسي","Real Sociedad II":"ريال سوسيداد ب","Leganés":"ليغانيس","CD Sabadell":"ساباديل","Eibar":"إيبار","FC Andorra":"أندورا","Real Oviedo":"ريال أوفييدو","Tenerife":"تينيريفي","Eldense":"إلدينسي","Cesena":"تشيزينا","Carrarese":"كاراريزي","Mantova":"مانتوفا","Ascoli":"أسكولي","Modena":"مودينا","Arezzo":"أريتسو","Padova":"بادوفا","Vicenza":"فيتشنزا","Juve Stabia":"يوفي ستابيا","Benevento":"بينيفنتو","1. FC Nürnberg":"نورنبرغ","VfL Bochum":"بوخوم","Kaiserslautern":"كايزرسلاوترن","SpVgg Greuther Fürth":"غرويتر فورت","Karlsruher SC":"كارلسروه","Holstein Kiel":"هولشتاين كيل","Hannover 96":"هانوفر","Hertha Berlin":"هيرتا برلين","Chesterfield":"تشسترفيلد","Cheltenham Town":"تشيلتنهام","Colchester United":"كولشيستر يونايتد","Mansfield Town":"مانسفيلد تاون","Exeter City":"إكستر سيتي","Stevenage":"ستيفنيج","Grimsby Town":"غريمسبي تاون","Oldham Athletic":"أولدهام","Port Vale":"بورت فايل","Leyton Orient":"ليتون أورينت","Reading":"ريدينغ","Stockport County":"ستوكبورت","Rochdale":"روتشديل","Newport County":"نيوبورت كاونتي","Rotherham United":"روثرهام","Bristol Rovers":"بريستول روفرز","Shrewsbury Town":"شروزبري تاون","Burton Albion":"بيرتون ألبيون","Wigan Athletic":"ويغان أتلتيك","Barnsley":"بارنسلي","York City":"يورك سيتي","Carlisle United":"كارلايل يونايتد","Dover Athletic":"دوفر أتلتيك","Leicester City":"ليستر سيتي","Barrow":"بارو","Kidderminster Harriers":"كيدرمينستر","Vanderbilt":"فاندربيلت","Baylor":"بايلور","Carolina Ascent FC":"كارولاينا أسنت","Lexington SC":"ليكسينغتون","Indiana":"إنديانا","Oregon State":"ولاية أوريغون","SMU":"جامعة ساذرن ميثوديست","South Carolina":"ساوث كارولاينا","DC Power FC":"دي سي باور","Sporting Jax":"سبورتينغ جاكس","Duke":"ديوك","Stanford":"ستانفورد","United States":"الولايات المتحدة","Mexico":"المكسيك","Deportivo Táchira":"ديبورتيفو تاتشيرا","Carabobo":"كارابوبو","Olympiacos":"أولمبياكوس","Guaraní":"غواراني","Sportivo Trinidense":"سبورتيفو ترينيدينسي","2 de Mayo":"2 دي مايو","Nacional Asunción":"ناسيونال أسونسيون","Sportivo Ameliano":"سبورتيفو أميليانو","Libertad":"ليبرتاد","Universitario":"أونيفرسيتاريو","Sport Huancayo":"سبورت هوانكايو","Japan":"اليابان","Brazil":"البرازيل","Western Sydney Wanderers FC":"ويسترن سيدني","Perth Glory FC":"بيرث غلوري","Akron Tolyatti":"أكرون تولياتي","Gazovik Orenburg":"أورينبورغ","Rodina Moscow":"رودينا موسكو","CSKA Moscow":"سيسكا موسكو","Zenit St Petersburg":"زينيت","FC Baltika Kaliningrad":"بالتيكا كالينينغراد","Akhmat Grozny":"أحمد غروزني","Lokomotiv Moscow":"لوكوموتيف موسكو","Azerbaijan":"أذربيجان","Saudi Arabia":"السعودية","Suriname":"سورينام","Aruba":"أروبا","Netherlands":"هولندا","Slovenia":"سلوفينيا","FC GOA":"غوا","Mumbai City FC":"مومباي سيتي","Inter Kashi":"إنتر كاشي","Mohun Bagan Super Giant":"موهون باغان","Singapore":"سنغافورة","Bangladesh":"بنغلاديش","Montenegro":"الجبل الأسود","Moldova":"مولدوفا","Al Fayha":"الفيحاء","Al Fateh":"الفتح","Al Riyadh":"الرياض","Al Hazem":"الحزم","Gateshead":"غيتسهيد","AFC Hornchurch":"هورنشيرش","Peterborough United":"بيتربره يونايتد","Oxford United":"أكسفورد يونايتد","Tranmere Rovers":"ترانمير روفرز","Salford City":"سالفورد سيتي","Walsall":"والسال","Crawley Town":"كراولي تاون","Aldershot Town":"ألدرشوت","Forest Green Rovers":"فورست غرين","Solihull Moors":"سوليهل مورز","Eastleigh":"إيستلي","Southend United":"ساوثند يونايتد","Harrogate Town":"هاروغيت تاون","Tamworth":"تامورث","Altrincham":"ألترينتشام","Worthing":"ورذينغ","Boston United":"بوسطن يونايتد","Yeovil Town":"يوفيل تاون","Hartlepool United":"هارتلبول","England":"إنجلترا","Ukraine":"أوكرانيا","Malta":"مالطا","Israel":"إسرائيل","Denmark":"الدنمارك","Zambia":"زامبيا","AGF":"آرهوس","Randers FC":"راندرس","Orlando Pirates":"أورلاندو بايرتس","RSB Berkane":"نهضة بركان","Golden Arrows":"غولدن أروز","Kruger United":"كروغر يونايتد","Milford FC":"ميلفورد","Kaizer Chiefs":"كايزر تشيفز","Mamelodi Sundowns":"ماميلودي صن داونز","Polokwane City FC":"بولوكواني سيتي","Sekhukhune United FC":"سيخوخوني يونايتد","AmaZulu":"أمازولو","Singida Black Stars":"سينغيدا بلاك ستارز","CR Belouizdad":"شباب بلوزداد","Red Arrows":"ريد أروز","AS Maniema Union":"مانييما يونيون","Iceland":"أيسلندا","Portugal":"البرتغال","FC Haka":"هاكا","Vantaan Jalkapalloseura":"فانتان","Aalesund":"أوليسوند","Bodo/Glimt":"بودو غليمت","Norway":"النرويج","Wales":"ويلز","Vålerenga":"فوليرينغا","Rosenborg":"روزنبورغ","Greenock Morton":"غرينوك مورتون","Inverness Caledonian Thistle":"إنفرنيس","Partick Thistle":"بارتيك ثيسل","Dunfermline Athletic":"دنفرملاين","Queen's Park":"كوينز بارك","Arbroath":"أربروث","Stenhousemuir":"ستينهاوسموير","Ayr United":"آير يونايتد","Aberdeen":"أبردين","Dundee United":"دندي يونايتد","Celtic":"سيلتيك","St Johnstone":"سانت جونستون","Dundee":"دندي","Falkirk":"فالكيرك","Motherwell":"ماذرويل","Kilmarnock":"كيلمارنوك","St Mirren":"سانت ميرين","Heart of Midlothian":"هارتس","Sweden":"السويد","Scotland":"اسكتلندا","Austria":"النمسا","Switzerland":"سويسرا","TSV Hartberg":"هارتبرغ","Grazer AK":"غراتسر","Rapid Vienna":"رابيد فيينا","LASK Linz":"لاسك لينز","CD Primeiro de Agosto":"بريميرو دي أغوستو","Raja Casablanca":"الرجاء الرياضي","Club Africain":"النادي الإفريقي","Young Africans":"يانغ أفريكانز","San Marino":"سان مارينو","Gibraltar":"جبل طارق","Republic of Ireland":"أيرلندا","Poland":"بولندا","Chinese Taipei":"تايبيه الصينية","Ecuador":"الإكوادور","Papua New Guinea":"بابوا غينيا الجديدة","Ghana":"غانا","South Africa":"جنوب أفريقيا","Uzbekistan":"أوزبكستان","Maghreb As De Fès":"المغرب الفاسي","Al Hilal Omdurman":"الهلال أم درمان","Manta F.C.":"مانتا","Mushuc Runa":"موشوك رونا","Aucas":"أوكاس","Universidad Católica (Quito)":"الجامعة الكاثوليكية (كيتو)","Liga de Quito":"ليغا دي كيتو","Independiente del Valle":"إنديبندينتي ديل فالي","Al Ahli Tripoli":"الأهلي طرابلس","AS FAR":"الجيش الملكي","Real Oruro":"ريال أورورو","Real Tomayapo":"ريال تومايابو","Universitario de Vinto":"أونيفرسيتاريو دي فينتو","Oriente Petrolero":"أورينتي بتروليرو","Talleres de Remedios":"تاييريس دي ريميديوس","Camioneros":"كاميونيروس","France":"فرنسا","Morocco":"المغرب","Italy":"إيطاليا","Finland":"فنلندا","Deportes Limache":"ديبورتيس ليماتشي","Deportes Concepcion":"ديبورتيس كونسيبسيون","Huachipato":"هواتشيباتو","Ñublense":"نيوبلينسي","La Serena":"لا سيرينا","Audax Italiano":"أوداكس إيطاليانو","Palestino":"بالستينو","Everton CD":"إيفرتون التشيلي","Xelajú MC":"شيلاخو","CD Guastatoya":"غواستاتويا","Everton":"إيفرتون","Fulham":"فولهام","Newcastle United":"نيوكاسل يونايتد","Sunderland":"سندرلاند","Tottenham Hotspur":"توتنهام هوتسبير","Arsenal":"آرسنال","Osasuna":"أوساسونا","Elche":"إلتشي","Athletic Club":"أتلتيك بيلباو","Real Madrid":"ريال مدريد","Getafe":"خيتافي","Valencia":"فالنسيا","Real Betis":"ريال بيتيس","Genoa":"جنوى","Torino":"تورينو","Lazio":"لاتسيو","Atalanta":"أتالانتا","Juventus":"يوفنتوس","Udinese":"أودينيزي","AC Milan":"ميلان","Parma":"بارما","Schalke 04":"شالكه","Borussia Dortmund":"بوروسيا دورتموند","Troyes":"تروا","Lyon":"ليون","Stade Rennais":"رين","Brest":"بريست","Marseille":"مارسيليا","Nice":"نيس","Gil Vicente":"جيل فيسنتي","Rio Ave":"ريو آفي","Casa Pia":"كاسا بيا","Estoril":"إستوريل","Heerenveen":"هيرنفين","Ajax Amsterdam":"أياكس","FC Utrecht":"أوتريخت","Go Ahead Eagles":"جو أهيد إيغلز","FC Twente":"تفينتي","ADO Den Haag":"دين هاخ","Excelsior":"إكسلسيور","Erzurum BB":"إرزوروم","Kocaelispor":"كوجالي سبور","Besiktas":"بشكتاش","Eyupspor":"أيوب سبور","Çorum FK":"تشوروم","FC Cincinnati":"سينسيناتي","FC Dallas":"دالاس","St. Louis CITY SC":"سانت لويس سيتي","River Plate":"ريفر بليت","Independiente":"إندبندينتي","Toluca":"تولوكا","Gamba Osaka":"غامبا أوساكا","Yokohama F. Marinos":"يوكوهاما إف مارينوس","Avispa Fukuoka":"أفيسبا فوكوكا","Machida Zelvia":"ماتشيدا زيلفيا","Burnley":"بيرنلي","Mallorca":"مايوركا","Castellón":"كاستيلون","Almería":"ألميريا","Ceuta":"سبتة","Sporting Gijón":"سبورتينغ خيخون","Granada":"غرناطة","Girona":"جيرونا","Real Valladolid":"ريال بلد الوليد","Cremonese":"كريمونيزي","Sudtirol":"سود تيرول","St. Pauli":"سانت باولي","TSV Eintracht Braunschweig":"أينتراخت براونشفايغ","VfL Wolfsburg":"فولفسبورغ","1. FC Magdeburg":"ماغدبورغ","Aurora":"أورورا","Grêmio":"جريميو","NAC Breda":"بريدا","Al Ahly":"الأهلي","Peñarol":"بينارول"};
for(var k2 in T2)if(Object.prototype.hasOwnProperty.call(T2,k2)&&!Object.prototype.hasOwnProperty.call(T,k2))T[k2]=T2[k2];
/* Clubs ajoutés (Ukraine, Russie) : n'écrasent jamais une entrée existante. */
var T3={"Kharkiv":"خاركيف","Metalist 1925 Kharkiv":"ميتاليست 1925 خاركيف","Metalist Kharkiv":"ميتاليست خاركيف","Karpaty Lviv":"كارباتي لفيف","Dynamo Kyiv":"دينامو كييف","Dynamo Kiev":"دينامو كييف","Dinamo Kyiv":"دينامو كييف","Zorya Luhansk":"زوريا لوغانسك","Kryvbas Kryvyi Rih":"كريفباس كريفي ريه","Kryvbas":"كريفباس","Polissya Zhytomyr":"بوليسيا جيتومير","Polissya":"بوليسيا","Veres Rivne":"فيريس ريفني","Rukh Lviv":"روخ لفيف","Oleksandriya":"أولكسندريا","LNZ Cherkasy":"إل إن زد تشيركاسي","Obolon Kyiv":"أوبولون كييف","Obolon":"أوبولون","Kolos Kovalivka":"كولوس كوفاليفكا","Epitsentr":"إبيتسنتر","Epitsentr Kamianets-Podilskyi":"إبيتسنتر كامياني","Chornomorets Odesa":"تشورنومورتس أوديسا","Livyi Bereh":"ليفي بيريه","Inhulets Petrove":"إنهوليتس","Dnipro-1":"دنيبرو-1","SC Dnipro-1":"دنيبرو-1","Vorskla Poltava":"فورسكلا بولتافا","Dynamo Moscow":"دينامو موسكو","Sochi":"سوتشي","Krylya Sovetov":"كريليا سوفيتوف","Orenburg":"أورنبورغ","Baltika":"بالتيكا","Nizhny Novgorod":"نيجني نوفغورود","Torpedo Moscow":"توربيدو موسكو","Ratchaburi FC":"راتشابوري","Ratchaburi":"راتشابوري","Uthai Thani":"أوثاي ثاني","Uthai Thani FC":"أوثاي ثاني","Buriram United":"بوريرام يونايتد","Thai Port FC":"ثاي بورت","Port FC":"بورت","Chiangrai United":"تشيانغراي يونايتد","Chiang Rai United":"تشيانغراي يونايتد","Ayutthaya FC":"أيوتايا","Ayutthaya United":"أيوتايا يونايتد","Bangkok United":"بانكوك يونايتد","Muangthong United":"موانغ ثونغ يونايتد","BG Pathum United":"بي جي باتوم يونايتد","Chonburi FC":"تشونبوري","Nakhon Ratchasima":"ناخون راتشاسيما","Lamphun Warriors":"لامفون واريورز","Sukhothai FC":"سوخوثاي","Khon Kaen United":"خون كاين يونايتد","Prachuap FC":"براتشواب","Nongbua Pitchaya":"نونغبوا بيتشايا","Police Tero":"بوليس تيرو","Rayong FC":"رايونغ","Lampang FC":"لامبانغ","Samut Prakan City":"ساموت براكان سيتي","Trat FC":"تراد","Kanchanaburi Power":"كانشانابوري باور","Chiangmai":"تشيانغ ماي","Chiang Mai":"تشيانغ ماي","Hay Al Wadi":"حي الوادي","Haidob Al Nuhod":"هيدوب النهود","Al Hilal Omdurman":"الهلال أم درمان","Al Hilal Club Omdurman":"الهلال أم درمان","Al Merrikh":"المريخ","Al Merreikh":"المريخ","Al Merrikh Omdurman":"المريخ أم درمان","Al Ahli Shendi":"الأهلي شندي","Al Ahli Merowe":"الأهلي مروي","Al Amal Atbara":"الأمل عطبرة","Al Hilal Kadougli":"هلال كادقلي","Al Hilal Al Ubayyid":"الهلال الأبيض","Al Hilal El Obeid":"الهلال الأبيض","Al Neel Al Hasahisa":"النيل الحصاحيصا","Al Ahli Khartoum":"الأهلي الخرطوم","Khartoum National":"الخرطوم الوطني"};
for(var k3 in T3)if(Object.prototype.hasOwnProperty.call(T3,k3)&&!Object.prototype.hasOwnProperty.call(T,k3))T[k3]=T3[k3];
var has=Object.prototype.hasOwnProperty,L={},k;
for(k in T)if(has.call(T,k))L[k.toLowerCase()]=T[k];
var X={"Eredivisie":"الدوري الهولندي","Süper Lig":"الدوري التركي","J1 League":"الدوري الياباني","J2 League":"الدوري الياباني الدرجة الثانية","Championship":"دوري الدرجة الأولى الإنجليزي","Ligue 2":"الدوري الفرنسي الدرجة الثانية","LaLiga 2":"الدوري الإسباني الدرجة الثانية","Serie B":"الدوري الإيطالي الدرجة الثانية","2. Bundesliga":"الدوري الألماني الدرجة الثانية","FA Cup":"كأس الاتحاد الإنجليزي","MLS":"الدوري الأمريكي","Liga MX":"الدوري المكسيكي","Liga Portugal 2":"الدوري البرتغالي الدرجة الثانية","Eerste Divisie":"الدوري الهولندي الدرجة الثانية","Botola Pro":"البطولة المغربية","Saudi Pro League":"دوري روشن السعودي","Scottish Premiership":"الدوري الاسكتلندي الممتاز","Jupiler Pro League":"الدوري البلجيكي","Ligue des champions":"دوري أبطال أوروبا","Ligue Europa":"الدوري الأوروبي","Ligue Conférence":"دوري المؤتمر الأوروبي","League One":"الدرجة الثالثة الإنجليزية","League Two":"الدرجة الرابعة الإنجليزية","Coppa Italia":"كأس إيطاليا","Copa del Rey":"كأس ملك إسبانيا","DFB-Pokal":"كأس ألمانيا","Coupe de France":"كأس فرنسا","Autres matchs du jour":"مباريات أخرى اليوم","Football — autres compétitions":"كرة القدم — بطولات أخرى","Autres compétitions":"بطولات أخرى","États-Unis":"الولايات المتحدة","Pays-Bas":"هولندا","Angleterre":"إنجلترا","Écosse":"اسكتلندا","Pays de Galles":"ويلز","Irlande du Nord":"أيرلندا الشمالية","Irlande":"أيرلندا","Allemagne":"ألمانيا","Espagne":"إسبانيا","Italie":"إيطاليا","Portugal":"البرتغال","Brésil":"البرازيل","Maroc":"المغرب","Belgique":"بلجيكا","Turquie":"تركيا","Argentine":"الأرجنتين","Canada":"كندا","Mexique":"المكسيك","Japon":"اليابان","Arabie saoudite":"السعودية","Égypte":"مصر","Algérie":"الجزائر","Tunisie":"تونس","Libye":"ليبيا","Afrique du Sud":"جنوب إفريقيا","Cameroun":"الكاميرون","Côte d'Ivoire":"ساحل العاج","Sénégal":"السنغال","Nigeria":"نيجيريا","Ghana":"غانا","Mozambique":"موزمبيق","Mauritania":"موريتانيا","Mauritanie":"موريتانيا","Guinea":"غينيا","Guinée":"غينيا","Togo":"توغو","Suisse":"سويسرا","Autriche":"النمسا","Danemark":"الدنمارك","Suède":"السويد","Norvège":"النرويج","Finlande":"فنلندا","Pologne":"بولندا","Grèce":"اليونان","Russie":"روسيا","Ukraine":"أوكرانيا","Colombie":"كولومبيا","Chili":"تشيلي","Paraguay":"باراغواي","Pérou":"بيرو","Équateur":"الإكوادور","El Salvador":"السلفادور","Venezuela":"فنزويلا","Bolivie":"بوليفيا","Australie":"أستراليا","Corée du Sud":"كوريا الجنوبية","Chine":"الصين","Qatar":"قطر","Émirats arabes unis":"الإمارات","Inde":"الهند","Indonésie":"إندونيسيا","Thaïlande":"تايلاند","Israël":"إسرائيل","Croatie":"كرواتيا","Serbie":"صربيا","Roumanie":"رومانيا","Tchéquie":"التشيك","Slovaquie":"سلوفاكيا","Slovénie":"سلوفينيا","Hongrie":"المجر","Bulgarie":"بلغاريا","Islande":"أيسلندا","Chypre":"قبرص","Albanie":"ألبانيا","Géorgie":"جورجيا","Arménie":"أرمينيا","Azerbaïdjan":"أذربيجان","Kazakhstan":"كازاخستان","Cuba":"كوبا","Costa Rica":"كوستاريكا","Panama":"بنما","Jamaïque":"جامايكا","Haïti":"هايتي","Nouvelle-Zélande":"نيوزيلندا","Afrique":"إفريقيا","Europe":"أوروبا","Asie":"آسيا","Monde":"العالم"};
var XL={};for(k in X)if(has.call(X,k))XL[k.toLowerCase()]=X[k];
function tr(s){
  var q=(s||"").replace(/\s+/g," ").trim();
  if(!q)return null;
  if(has.call(T,q))return T[q];
  var l=q.toLowerCase();
  if(has.call(L,l))return L[l];
  if(has.call(X,q))return X[q];
  return has.call(XL,l)?XL[l]:null;
}
/* Zones où le nom du club est au milieu d'une phrase (BUT ! X 1-0 Y, titres de buteurs, stats...) */
var PART=".sn-text,.tm,.pitch-teams,.sm-teams,.d-head,.d-h2h,.d-lineups h4,h4,caption";
var SKIP={SCRIPT:1,STYLE:1,TEXTAREA:1,NOSCRIPT:1,OPTION:1,TITLE:1};
var RX=null;
function rx(){
  if(RX)return RX;
  var keys=Object.keys(T).filter(function(x){return x.length>=4;}).sort(function(a,b){return b.length-a.length;})
    .map(function(x){return x.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");});
  RX=new RegExp("(^|[^A-Za-z0-9\\u00C0-\\u024F])("+keys.join("|")+")(?=$|[^A-Za-z0-9\\u00C0-\\u024F])","g");
  return RX;
}
/* Bandeau défilant du haut : compétitions, états des matchs, équipes et résumé du jour en arabe. */
var TKC={"Espagne":"إسبانيا","Pays-Bas":"هولندا","Angleterre":"إنجلترا","Écosse":"اسكتلندا","Pays de Galles":"ويلز","Irlande du Nord":"أيرلندا الشمالية","Allemagne":"ألمانيا","France":"فرنسا","Italie":"إيطاليا","Portugal":"البرتغال","Brésil":"البرازيل","Maroc":"المغرب","Belgique":"بلجيكا","Turquie":"تركيا","Argentine":"الأرجنتين","États-Unis":"الولايات المتحدة","Canada":"كندا","Mexique":"المكسيك","Japon":"اليابان","Arabie saoudite":"السعودية","Égypte":"مصر","Algérie":"الجزائر","Tunisie":"تونس","Afrique du Sud":"جنوب إفريقيا","Nigeria":"نيجيريا","Europe":"أوروبا","Suisse":"سويسرا","Autriche":"النمسا","Danemark":"الدنمارك","Suède":"السويد","Norvège":"النرويج","Pologne":"بولندا","Grèce":"اليونان","Russie":"روسيا","Ukraine":"أوكرانيا","Colombie":"كولومبيا","Chili":"تشيلي","Uruguay":"الأوروغواي","Paraguay":"باراغواي","Pérou":"بيرو","Équateur":"الإكوادور","Venezuela":"فنزويلا","Bolivie":"بوليفيا","Irlande":"أيرلندا","Australie":"أستراليا","Corée du Sud":"كوريا الجنوبية","Chine":"الصين","Qatar":"قطر","Émirats arabes unis":"الإمارات","Inde":"الهند","Indonésie":"إندونيسيا","Thaïlande":"تايلاند","Israël":"إسرائيل","Croatie":"كرواتيا","Serbie":"صربيا","Roumanie":"رومانيا","Tchéquie":"التشيك","Monde":"العالم","Afrique":"إفريقيا","Asie":"آسيا","Océanie":"أوقيانوسيا","Amérique du Nord":"أمريكا الشمالية","Amérique du Sud":"أمريكا الجنوبية"};
var TKF={"Angleterre · Premier League":"الدوري الإنجليزي الممتاز","Espagne · LaLiga":"الدوري الإسباني","Allemagne · Bundesliga":"الدوري الألماني","Italie · Serie A":"الدوري الإيطالي","France · Ligue 1":"الدوري الفرنسي","France · Ligue 2":"الدوري الفرنسي الدرجة الثانية","Maroc · Botola Pro":"البطولة المغربية","Portugal · Liga Portugal (Primeira Liga)":"الدوري البرتغالي","Pays-Bas · Eredivisie":"الدوري الهولندي","Belgique · Jupiler Pro League":"الدوري البلجيكي","Turquie · Süper Lig":"الدوري التركي","Arabie saoudite · Saudi Pro League":"دوري روشن السعودي","Égypte · Premier League égyptienne":"الدوري المصري الممتاز","Algérie · Ligue 1":"الدوري الجزائري","Tunisie · Ligue 1":"الدوري التونسي"};
var TKB={"UEFA Champions League":"دوري أبطال أوروبا","Champions League":"دوري الأبطال","Ligue des champions":"دوري الأبطال","UEFA Europa League":"الدوري الأوروبي","Europa League":"الدوري الأوروبي","UEFA Europa Conference League":"دوري المؤتمر","UEFA Conference League":"دوري المؤتمر","Conference League":"دوري المؤتمر","UEFA Nations League":"دوري الأمم الأوروبية","FIFA World Cup":"كأس العالم","World Cup":"كأس العالم","FIFA Club World Cup":"كأس العالم للأندية","CAF Champions League":"دوري أبطال إفريقيا","AFC Champions League":"دوري أبطال آسيا","AFC Champions League Elite":"دوري أبطال آسيا للنخبة","CONMEBOL Libertadores":"كوبا ليبرتادوريس","Copa Libertadores":"كوبا ليبرتادوريس","CONMEBOL Sudamericana":"كوبا سود أمريكانا","Copa Sudamericana":"كوبا سود أمريكانا","International Friendly":"مباريات ودية","Friendly":"مباريات ودية","Club Friendly":"مباريات ودية للأندية","FA Cup":"كأس الاتحاد","Carabao Cup (EFL Cup)":"كأس الرابطة","EFL Championship":"دوري الدرجة الأولى","Championship":"دوري الدرجة الأولى","League One":"الدرجة الثالثة","League Two":"الدرجة الرابعة","LaLiga 2":"الدرجة الثانية","2. Bundesliga":"الدرجة الثانية","Serie B":"الدرجة الثانية","Copa del Rey":"كأس الملك","Supercopa de España":"كأس السوبر","DFB-Pokal":"كأس ألمانيا","Coppa Italia":"كأس إيطاليا","Coupe de France":"كأس فرنسا","KNVB Beker":"كأس هولندا","Taça de Portugal":"كأس البرتغال","Premier League":"الدوري الممتاز","Premiership":"الدوري الممتاز","Scottish Premiership":"الدوري الممتاز","Pro League":"دوري المحترفين","Liga MX":"الدوري المكسيكي","MLS":"الدوري الأمريكي","Brasileirão Série A":"الدوري البرازيلي","Liga Profesional Argentina":"الدوري الأرجنتيني","Autres compétitions":"بطولات أخرى"};
var TKS={"Terminé":"انتهت","Reporté":"مؤجلة","● HT":"● استراحة","● Halftime":"● استراحة","● FT":"● انتهت","matchs aujourd'hui ·":"مباريات اليوم ·","en direct · ⚽":"مباشرة · ⚽","buts marqués":"أهداف مسجلة","الأهداف المسجلة":"أهداف مسجلة"};
function tkComp(q){
  if(has.call(TKF,q))return TKF[q];
  var i=q.indexOf(" · ");
  if(i<0)return has.call(TKB,q)?TKB[q]:(has.call(TKC,q)?TKC[q]:null);
  var c=q.slice(0,i),b=q.slice(i+3);
  if(!has.call(TKC,c))return null;
  return TKC[c]+" · "+(has.call(TKB,b)?TKB[b]:b);
}
function tkText(p,v){
  var q=v.replace(/\s+/g," ").trim(),r=null;
  if(!q)return v;
  if(has.call(TKS,q))r=TKS[q];
  else if(/^● \d[\d+' ]*$/.test(q))r="● \u2066"+q.slice(2)+"\u2069"; /* minute isolée : 55' et non '55 */
  else if(p.classList&&p.classList.contains("t-comp"))r=tkComp(q);
  else{
    var m=/^(.+?) vs (.+)$/.exec(q);
    if(m)r=(tr(m[1])||m[1])+" ضد "+(tr(m[2])||m[2]);
    else r=tr(q);
  }
  if(r===null||r===q)return v;
  return v.match(/^\s*/)[0]+r+v.match(/\s*$/)[0];
}
/* Dates françaises résiduelles (« Hier : samedi 5 décembre 2026 ») */
var DJ={lundi:"\u0627\u0644\u0627\u062b\u0646\u064a\u0646",mardi:"\u0627\u0644\u062b\u0644\u0627\u062b\u0627\u0621",mercredi:"\u0627\u0644\u0623\u0631\u0628\u0639\u0627\u0621",jeudi:"\u0627\u0644\u062e\u0645\u064a\u0633",vendredi:"\u0627\u0644\u062c\u0645\u0639\u0629",samedi:"\u0627\u0644\u0633\u0628\u062a",dimanche:"\u0627\u0644\u0623\u062d\u062f"};
var DM={janvier:"\u064a\u0646\u0627\u064a\u0631","f\u00e9vrier":"\u0641\u0628\u0631\u0627\u064a\u0631",mars:"\u0645\u0627\u0631\u0633",avril:"\u0623\u0628\u0631\u064a\u0644",mai:"\u0645\u0627\u064a\u0648",juin:"\u064a\u0648\u0646\u064a\u0648",juillet:"\u064a\u0648\u0644\u064a\u0648","ao\u00fbt":"\u0623\u063a\u0633\u0637\u0633",septembre:"\u0633\u0628\u062a\u0645\u0628\u0631",octobre:"\u0623\u0643\u062a\u0648\u0628\u0631",novembre:"\u0646\u0648\u0641\u0645\u0628\u0631","d\u00e9cembre":"\u062f\u064a\u0633\u0645\u0628\u0631"};
var DP={"matchs de foot aujourd'hui":"\u0645\u0628\u0627\u0631\u064a\u0627\u062a \u0643\u0631\u0629 \u0627\u0644\u0642\u062f\u0645 \u0627\u0644\u064a\u0648\u0645",hier:"\u0623\u0645\u0633","aujourd'hui":"\u0627\u0644\u064a\u0648\u0645",demain:"\u063a\u062f\u0627\u064b"};
var DX=new RegExp("^(\\s*)(?:(Matchs de foot aujourd['\u2019]hui|Hier|Aujourd['\u2019]hui|Demain) : )?("+Object.keys(DJ).join("|")+") (\\d{1,2})(?:er)? ("+Object.keys(DM).join("|").replace(/\u00e9/g,"[\u00e9e]").replace(/\u00fb/g,"[\u00fbu]")+") (\\d{4})(\\s*)$","i");
function frDate(v){
  var m=DX.exec(v);if(!m)return null;
  var mo=DM[m[5].toLowerCase().replace("fevrier","f\u00e9vrier").replace("decembre","d\u00e9cembre").replace("aout","ao\u00fbt")];if(!mo)return null;
  var pre=m[2]?DP[m[2].toLowerCase().replace("\u2019","'")]+" : ":"";
  return m[1]+pre+DJ[m[3].toLowerCase()]+" "+m[4]+" "+mo+" "+m[6]+m[7];
}
/* Translittération automatique latin -> arabe pour les noms de clubs absents du dictionnaire (solution de secours). */
var TL_DROP={fc:1,sc:1,ac:1,cf:1,fk:1,sk:1,cd:1,ud:1,sd:1,bk:1,"if":1,ik:1,afc:1,fsc:1,sv:1,tsv:1,vfb:1,vfl:1,rb:1,ssc:1,as:1,us:1,ss:1};
var TL_WORD={"united":"يونايتد","city":"سيتي","town":"تاون","rovers":"روفرز","athletic":"أتلتيك","athletico":"أتلتيكو","atletico":"أتلتيكو","real":"ريال","sporting":"سبورتينغ","sport":"سبورت","club":"كلوب","dynamo":"دينامو","dinamo":"دينامو","olympique":"أولمبيك","racing":"راسينغ","deportivo":"ديبورتيفو","inter":"إنتر","wanderers":"واندرارز","albion":"ألبيون","county":"كاونتي","rangers":"رينجرز","juniors":"خونيورز","academy":"أكاديمي","youth":"يوث","women":"سيدات","ladies":"سيدات","reserves":"الاحتياط","north":"الشمال","south":"الجنوب","east":"الشرق","west":"الغرب","new":"نيو","old":"أولد","saint":"سانت","san":"سان","santa":"سانتا","sao":"ساو","villa":"فيلا","star":"ستار","stars":"ستارز","lions":"ليونز","tigers":"تايغرز","eagles":"إيغلز","warriors":"واريورز","power":"باور","pharaohs":"الفراعنة","port":"بورت","police":"بوليس","national":"الوطني","army":"الجيش","bank":"بنك","steel":"ستيل","young":"يانغ","boys":"بويز","fc.":""};
var TL_STOP={match:1,matchs:1,matches:1,live:1,direct:1,scores:1,score:1,radio:1,tv:1,league:1,cup:1,ligue:1,liga:1,copa:1,coupe:1,coppa:1,championship:1,division:1,group:1,groupe:1,round:1,final:1,finale:1,quarter:1,semi:1,standings:1,table:1,today:1,tomorrow:1,yesterday:1,vs:1,pts:1,min:1,plus:1,tous:1,toutes:1,voir:1,aucun:1,aucune:1,pour:1,dans:1,les:1,des:1,une:1,sur:1,par:1,avec:1,sans:1,erreur:1,error:1,loading:1,search:1,home:1,away:1,stats:1,news:1,video:1,favoris:1,favorites:1,lineup:1,lineups:1,goals:1,assists:1,cards:1,shots:1,fouls:1,corners:1,offsides:1,possession:1,total:1,buteurs:1,clubs:1,players:1,player:1,time:1,date:1,kickoff:1,halftime:1,postponed:1,cancelled:1,canceled:1,delayed:1,suspended:1,abandoned:1,scheduled:1,pro:1,footlive:1,supercup:1,supercoupe:1,qualifiers:1,qualification:1,qualifying:1,playoff:1,playoffs:1,friendlies:1,friendly:1,trophy:1,nations:1,champions:1,europa:1,conference:1,world:1,monde:1,africa:1,afrique:1,asia:1,europe:1,premier:1,serie:1,bundesliga:1,laliga:1,mls:1,ncaa:1,uefa:1,fifa:1,caf:1,afc:1,concacaf:1,conmebol:1,ofc:1};
function tlWord(w){
  var o=[],n=w.length,i=0,pc=false,out='';
  function V(ch){return 'aeiou'.indexOf(ch)>=0;}
  function push(a){if(out.length&&out.charAt(out.length-1)===a&&(a==='ي'||a==='و'||a==='ا'))return;out+=a;}
  while(i<n){
    var c=w.charAt(i),t2=w.substr(i,2),t3=w.substr(i,3),nx=w.charAt(i+1),first=(i===0),last=(i===n-1);
    if(t3==='sch'){push('ش');i+=3;continue;}
    if(t3==='tch'){push('تش');i+=3;continue;}
    if(t2==='ch'||t2==='cz'){push('تش');i+=2;continue;}
    if(t2==='sh'){push('ش');i+=2;continue;}
    if(t2==='kh'){push('خ');i+=2;continue;}
    if(t2==='th'){push('ث');i+=2;continue;}
    if(t2==='ph'){push('ف');i+=2;continue;}
    if(t2==='gh'){push('غ');i+=2;continue;}
    if(t2==='ck'){push('ك');i+=2;continue;}
    if(t2==='qu'){push('كو');i+=2;continue;}
    if(t2==='dj'||t2==='zh'){push('ج');i+=2;continue;}
    if(t2==='ts'){push('تس');i+=2;continue;}
    if((t2==='gu')&&'eiy'.indexOf(w.charAt(i+2))>=0){push('غ');i+=2;continue;}
    if(t2==='ai'||t2==='ay'){push('ا');push('ي');i+=2;continue;}
    if(t2==='ee'||t2==='ea'||t2==='ie'||t2==='ei'||t2==='ey'){push('ي');i+=2;continue;}
    if(t2==='oo'||t2==='ou'||t2==='ue'){push('و');i+=2;continue;}
    if(t2==='au'||t2==='aw'||t2==='ow'){push('ا');push('و');i+=2;continue;}
    if(t2==='oa'){push('و');push('ا');i+=2;continue;}
    if(c==='a'){push(first?'أ':'ا');i++;continue;}
    if(c==='e'){ if(last&&n>2&&!V(w.charAt(i-1))){push('ي');} else push(first?'إ':'ي'); i++;continue;}
    if(c==='i'){push(first?'إ':'ي');i++;continue;}
    if(c==='o'){ if(first){push('أ');push('و');} else push('و'); i++;continue;}
    if(c==='u'){ if(first){push('أ');push('و');} else push('و'); i++;continue;}
    if(c==='y'){push('ي');i++;continue;}
    if(c==='c'){push('eiy'.indexOf(nx)>=0&&nx?'س':'ك');i++;continue;}
    if(c==='g'){push('eiy'.indexOf(nx)>=0&&nx?'ج':'غ');i++;continue;}
    if(c==='x'){push('ك');push('س');i++;continue;}
    var M={b:'ب',d:'د',f:'ف',h:'ه',j:'ج',k:'ك',l:'ل',m:'م',n:'ن',p:'ب',q:'ق',r:'ر',s:'س',t:'ت',v:'ف',w:'و',z:'ز'};
    if(M[c]){ if(!(i>0&&w.charAt(i-1)===c))push(M[c]); i++;continue;}
    i++;
  }
  return out;
}
/* Retourne le nom en arabe, ou null si le texte ne ressemble pas à un nom de club. */
function tlName(v){
  var s=(v||'').replace(/\s+/g,' ').trim();
  if(s.length<4||s.length>40)return null;
  if(!/^[A-Za-z\u00C0-\u024F0-9'’.\- ]+$/.test(s))return null;
  if(/[éèêàçôîûïëùœ]/i.test(s))return null;
  if((s.match(/[A-Za-z]/g)||[]).length<4)return null;
  if(s===s.toUpperCase()&&s.length<=5)return null;
  var toks=s.replace(/[’']/g,'').split(/[\s\-]+/).filter(Boolean),res=[],letters=0;
  var low=toks.map(function(x){return x.toLowerCase().replace(/\./g,'');});
  for(var i=0;i<low.length;i++){if(TL_STOP[low[i]])return null;}
  var keep=low.filter(function(x){return !TL_DROP[x];});
  if(!keep.length)return null;
  for(var j=0;j<keep.length;j++){
    var w=keep[j].normalize('NFD').replace(/[\u0300-\u036f]/g,'');
    if(/^\d+$/.test(w)){res.push(w);continue;}
    if(TL_WORD[w]!==undefined){if(TL_WORD[w])res.push(TL_WORD[w]);continue;}
    if((w==='al'||w==='el')&&j<keep.length-1){var nw=keep[j+1].normalize('NFD').replace(/[\u0300-\u036f]/g,'');var nt=TL_WORD[nw]!==undefined?TL_WORD[nw]:tlWord(nw);res.push('ال'+nt);j++;continue;}
    if(/^\d/.test(w)||/\d/.test(w)){res.push(w);continue;}
    var a=tlWord(w);if(!a)return null;res.push(a);
  }
  var r=res.join(' ').trim();
  return /[\u0600-\u06FF]/.test(r)?r:null;
}

/* Noms absents du dictionnaire : translittération automatique, appliquée après un court délai (les autres scripts ont alors déjà traduit ce qu'ils connaissent). */
var TLQ=[],TLT=null,TLX="button,select,option,label,input,nav,footer,[role=tab],[role=button],[data-no-translit],#fl-missing";
function tlFlush(){
  TLT=null;var q=TLQ;TLQ=[];
  for(var i=0;i<q.length;i++){
    var n=q[i][0],v=q[i][1];
    if(!n.parentNode||n.nodeValue!==v)continue;
    var nm=tlName(v);if(!nm)continue;
    var m=v.match(/^(\s*)[\s\S]*?(\s*)$/);
    n.nodeValue=(m?m[1]:"")+nm+(m?m[2]:"");
  }
}
function tlQueue(n,v){
  var p=n.parentNode;
  if(!p||!p.closest||p.closest(TLX))return;
  TLQ.push([n,v]);
  if(!TLT)TLT=setTimeout(tlFlush,700);
}
/* Mode diagnostic : ajouter ?missing=1 à l'adresse d'une page arabe pour lister tout ce qui reste en caractères latins. */
function showMissing(){
  var old=document.getElementById("fl-missing");if(old)old.remove();
  var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),seen={},lines=[],x;
  while((x=w.nextNode())){
    var p=x.parentNode,v=(x.nodeValue||"").replace(/\s+/g," ").trim();
    if(!p||SKIP[p.nodeName]||!v||!/[A-Za-z\u00C0-\u024F]{2}/.test(v))continue;
    if(p.closest&&p.closest("#fl-missing"))continue;
    var cls=(p.className&&p.className.baseVal===undefined?p.className:"")||"";
    var key=v+"|"+cls;if(seen[key])continue;seen[key]=1;
    lines.push(p.nodeName.toLowerCase()+(cls?"."+String(cls).trim().split(/\s+/).join("."):"")+"  |  "+v);
  }
  var box=document.createElement("div");box.id="fl-missing";
  box.style.cssText="position:fixed;left:0;right:0;bottom:0;height:48vh;z-index:99999;background:#0b1220;color:#fff;border-top:2px solid #2ee59d;padding:8px;font:12px/1.4 monospace;direction:ltr;display:flex;flex-direction:column;gap:6px";
  var bar=document.createElement("div");bar.style.cssText="display:flex;gap:8px;align-items:center";
  var tt=document.createElement("b");tt.textContent="Textes encore en latin : "+lines.length;
  var b1=document.createElement("button"),b2=document.createElement("button"),ta=document.createElement("textarea");
  b1.textContent="Copier";b2.textContent="Fermer";
  [b1,b2].forEach(function(b){b.style.cssText="padding:6px 12px;border-radius:8px;border:0;background:#2ee59d;color:#032;font-weight:700";});
  ta.readOnly=true;ta.value=lines.join("\n");ta.style.cssText="flex:1;width:100%;background:#111a2b;color:#cfe;border:1px solid #234;border-radius:8px;padding:6px;font:11px/1.35 monospace;direction:ltr";
  b1.onclick=function(){ta.select();try{document.execCommand("copy");}catch(e){}};
  b2.onclick=function(){box.remove();};
  bar.appendChild(tt);bar.appendChild(b1);bar.appendChild(b2);box.appendChild(bar);box.appendChild(ta);document.body.appendChild(box);
}
window.footliveMissing=showMissing;
function fixText(n){
  var p=n.parentNode,v=n.nodeValue;
  if(p&&v&&p.closest&&p.closest(".ticker-item")){var tk=tkText(p,v);if(tk!==v)n.nodeValue=tk;return;}
  if(!p||!v||SKIP[p.nodeName]||!/[A-Za-z\u00C0-\u024F]/.test(v))return;
  var fd=frDate(v);if(fd){n.nodeValue=fd;return;}
  var fb=/^(\s*)Football \u00b7 (.+?)(\s*)$/.exec(v);
  if(fb){n.nodeValue=fb[1]+"\u0643\u0631\u0629 \u0627\u0644\u0642\u062f\u0645 \u00b7 "+(tr(fb[2])||fb[2])+fb[3];return;}
  var t=tr(v);
  if(t===null){
    /* « تابع هذا الفريق : X », « كرة القدم · Pays » */
    var s=/^([\s\S]*[\u0600-\u06FF][\s\S]*?(?: : | · ))([^\u0600-\u06FF]+?)\s*$/.exec(v),n2=s&&tr(s[2]);
    if(n2){n.nodeValue=s[1]+n2;return;}
  }
  if(t!==null){
    var m=v.match(/^(\s*)[\s\S]*?(\s*)$/);
    n.nodeValue=(m?m[1]:"")+t+(m?m[2]:"");
    return;
  }
  /* Nom de club au milieu d'une phrase : traduit partout dans la page (en-tête de match, événements « (Real Madrid) », stats...) */
  var r=v.replace(rx(),function(a,pre,name){return pre+T[name];});
  if(r!==v){n.nodeValue=r;return;}
  tlQueue(n,v);
}
function walk(root){
  if(!root)return;
  if(root.nodeType===3){fixText(root);return;}
  if(root.nodeType!==1||SKIP[root.nodeName])return;
  var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null),a=[],x;
  while((x=w.nextNode()))a.push(x);
  for(var i=0;i<a.length;i++)fixText(a[i]);
}
/* Attributs (infobulles, lecteurs d'écran, images) */
function fixAttrs(root){
  if(!root||root.nodeType!==1)return;
  var els=[root].concat([].slice.call(root.querySelectorAll("[title],[aria-label],[alt]")));
  els.forEach(function(e){["title","aria-label","alt"].forEach(function(a){
    var v=e.getAttribute(a);if(!v)return;
    var r=tr(v);
    if(r===null){var s=/^(.*[\u0600-\u06FF].*?(?: : | · ))([^\u0600-\u06FF]+?)\s*$/.exec(v),n=s&&tr(s[2]);if(n)r=s[1]+n;}
    if(r===null){var r2=v.replace(rx(),function(x,pre,name){return pre+T[name];});if(r2!==v)r=r2;}
    if(r!==null&&r!==v)e.setAttribute(a,r);
  });});
}
function start(){
  fixAttrs(document.body);
  walk(document.body);
  if(/[?&]missing=1/.test(location.search))setTimeout(showMissing,3500);
  if(!window.MutationObserver)return;
  new MutationObserver(function(ms){
    for(var i=0;i<ms.length;i++){
      var m=ms[i];
      if(m.type==="characterData"){fixText(m.target);continue;}
      for(var j=0;j<m.addedNodes.length;j++){walk(m.addedNodes[j]);fixAttrs(m.addedNodes[j]);}
    }
  }).observe(document.body,{childList:true,subtree:true,characterData:true});
}
if(document.body)start();else document.addEventListener("DOMContentLoaded",start);
})();
