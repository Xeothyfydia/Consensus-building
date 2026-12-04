# Batch 3 Kalshi series -> family (hand-reviewed 2026-12-03). Every pool series is mapped in K3 or excluded in KEX3 with a reason.
K3={}
def fam(name,*ss):
    for s in ss: K3[s]=name
fam('album-release-dates-2026','KXALBUMRELEASEDATE','KXALBUMRELEASEDATEUZI'); fam('taylor-swift-showgirl-encore-length','KXALBUMLENGTH')
fam('trump-federal-agency-cuts-2026','KXAGENCIES'); fam('doj-anti-weaponization-fund-2026','KXANTIWEPTAX'); fam('white-house-ballroom-construction-2026','KXBALLROOMHALT')
fam('world-50-best-restaurants-2026','KXBESTRESTAURANT'); fam('bet-awards-2026','KXBET'); fam('biden-ghostwriter-tapes-release','KXBIDENTAPES')
fam('trump-bills-signed-fall-2026','KXBILLSCOUNT','KXBILLSSIGNED'); fam('us-business-applications-record-2026','KXBIZAPPS'); fam('todd-blanche-nomination-2026','KXBLANCHEWITHDRAW')
fam('nashville-airport-dolly-parton-renaming','KXBNADOLLY'); fam('broadway-weekly-attendance-fall-2026','KXBWAYATTENDANCEW'); fam('california-goat-herder-wage-2026','KXCAGOAT')
fam('us-credit-card-delinquency-q3-2026','KXCCDELINQ'); fam('cdc-director-confirmation-2026','KXCDCCONF'); fam('dni-nomination-2026','KXCLAYTONCONF','KXCLAYTONDNI','KXNEXTODNI','KXPULTEDNI')
fam('comey-charges-2026','KXCOMEYDISMISS'); fam('fcc-severs-confirmation-2027','KXCONFIRMSEVERS'); fam('comptroller-general-ueland-confirmation','KXCONFIRMUELAND')
fam('barbados-ambassador-greenwood-confirmation','KXGREENWOODCONF'); fam('cotton-candy-lobster-2026','KXCOTTONCANDYLOBSTER'); fam('nuclear-startup-criticality-2026','KXCRITICALITY')
fam('cyber-monday-online-spend-2026','KXCYBERMONSPEND'); fam('prime-day-online-spend-2026','KXPRIMESPEND'); fam('denmark-prime-minister-2026','KXDENMARKPM')
fam('house-discipline-votes-2026','KXEDWARDSCENSUREVOTES','KXHOUSEEXPEL','KXEXPELSWALWELLVOTES','KXHOUSECONTEMPTANY'); fam('save-america-act-2026','KXELECTIONBILL','KXVOTESAVEAMERICA')
fam('eurovision-2027-host-city','KXEUROVISIONHOST'); fam('faa-nationwide-ground-stop-cause-2026','KXFAAGROUNDSTOPLIFT','KXGROUNDSTOPCAUSE'); fam('samoa-falealili-1-by-election-2026','KXFALEALILI1')
fam('fda-camizestrant-approval','KXFDAAPPROVE'); fam('pacha-nyc-opening-2026','KXFESTIVALEVENTPACHNYC'); fam('fetterman-party-switch-2026','KXFETTERMANSWITCH')
fam('fisa-702-reauthorization-2026','KXFISAEXTEND'); fam('ftc-enforcement-targets-2026','KXFTCNEXT'); fam('g7-leader-departure-2026','KXG7LEADEROUT')
fam('us-gonorrhea-cases-2026','KXGONORRHEACOUNT'); fam('lake-america-renaming-2026','KXGOOGLELAKE'); fam('us-h5n1-human-cases-2026','KXH5N1COUNT')
fam('harvard-federal-research-revenue-fy2026','KXHARVARDFEDREV'); fam('james-beard-awards-2026','KXJAMESBEARD'); fam('kentucky-state-fair-ham-auction-2026','KXKYHAMRECORD')
fam('la-casa-de-los-famosos-s6','KXLACASADELOSFAMOSOS'); fam('dua-lipa-callum-turner-wedding','KXLIPATURNERLOCATION'); fam('love-island-uk-s13','KXLIUKELIMINATION')
fam('us-major-protest-2026','KXMAJORPROTEST'); fam('mrbeast-marriage-2026','KXMARRIAGEBEAST'); fam('dune-part-three-release-date','KXMEDIARELEASEDUNE3')
fam('miss-universe-2026','KXMISSUNIVERSE'); fam('the-odyssey-2026-box-office','KXMOVIEDELAYODYSSEY','KXMOVIELENGTH'); fam('national-guard-dc-deployment-2026','KXNATLGUARDDC')
fam('nauru-name-change-referendum','KXNAURURENAME'); fam('beam-risto-cel-bla','KXNEWDRUGAPPBEAM'); fam('intellia-lonvo-z-bla-2026','KXNEWDRUGAPPNTLA')
fam('new-glenn-launch-2026','KXNEWGLENN'); fam('charli-xcx-acl-2026-guests','KXPERFORM'); fam('black-panther-next-film-protagonist','KXPERFORMROLEBPANTHER')
fam('permitting-reform-bill-2026','KXPERMITBILL'); fam('white-house-press-briefings-2026','KXPRESSBRIEFINGCOUNT'); fam('rock-the-block-s7','KXROCKTHEBLOCK')
fam('bering-sea-snow-crab-2026-27','KXSNOWCRABCATCH'); fam('oklahoma-sq-832-minimum-wage-2026','KXSQ832'); fam('tiff-2026-peoples-choice-award','KXTIFF')
fam('trump-aca-rebates-2026','KXTRUMPACAREBATE'); fam('trump-public-apology-2026','KXTRUMPAPOLOGY'); fam('kennedy-center-trump-name-2026','KXTRUMPKENNEDYNAME')
fam('trump-national-address-2026','KXTRUMPNATIONALADDRESS'); fam('the-voice-season-30','KXVOICELIMINATION','KXVOICERANK'); fam('white-house-correspondents-dinner-2026','KXWHCA2')
KEX3={}
def ex(reason,*ss):
    for s in ss: KEX3[s]=reason
ex('us-midterms-2026 alias (Senate/House primaries and nominees, state offices, 3 Nov races, trifectas, candidates; batch 2 rule)',
 'KXAKDROPOUTAUG','KXAKPRIMARY','KXAKSENADVANCE','KXBURBANKBALLOT','KXCAINSCOM','KXCAINSCOMGEN','KXCASEN26','KXCROCKETTCAMPAIGN','KXDCDELD','KXDEMPROGRESSIVESENATESWEEP',
 'KXDEMTRIFECTA','KXGOPTRIFECTA','KXDENTONCOUNTYJUDGE','KXELPASOCOUNTYJUDGE','KXENDORSECOLLINS','KXFLEARLYVOTE','KXFULTONCHAIR','KXKXSENATEIAD','KXLASHERIFF','KXLEXMAYOR',
 'KXLOUISVILLEMAYOR','KXMEDNOMJUL','KXMONTGOMERYCOUNTYJUDGE','KXMOSD8','KXNDALR','KXNVCONTROLLER','KXOHAUDITOR','KXPLATNERREPLACE','KXPRIMARYCOUNTY','KXPRIMARYPLACE',
 'KXPROGSWEEP','KXPUBLICTALARICO','KXSAMEPARTYCONGRESS','KXSCRSENSRUN','KXTRUMPDEMDISTRICTS','KXTXCOMPTROLLER','KXTARRANTCOUNTYJUDGE','KXSTPETERSBURGMAYOR',
 'KXBEXARCOUNTYJUDGE','KXHARRISCOUNTYJUDGE','KXWILCOJUDGE','KXCPSBOARDPRES','KXPROVIDENCEMAYOR','KXSFD8',
 *[s for s in 'KXSENATECOD KXSENATECOR KXSENATEDER KXSENATEFLD KXSENATEFLR KXSENATEIAR KXSENATEKSD KXSENATEMAD KXSENATEMAR KXSENATEMED KXSENATEMER KXSENATEMID KXSENATEMIR KXSENATEMNR KXSENATEMTD KXSENATENHD KXSENATENHR KXSENATENJR KXSENATEOKD KXSENATEOKR KXSENATERID KXSENATERIR KXSENATESCD KXSENATESCR KXSENATESDR KXSENATEVAD KXSENATEVAR KXSENATEWYR'.split()])
ex('used family tallahassee-mayoral-election-2026','KXTALLAHASSEEMAYOR'); ex('used family krakow-mayoral-election-2026','KXKRAKOWMAYOR'); ex('used family quito-mayoral-election-2026','KXQUITOMAYOR')
ex('used family armenia-parliamentary-election-2026','KXARMENIAPARLI'); ex('used family hungary-presidency-2026','KXSULYOKOUT'); ex('used family us-cuba-diplomacy-2026 alias','KXDIAZOUT')
ex('used family trump-pardons-2026','KXPARDONSTRUMP'); ex('used family congress-recess-timing-2026','KXADJOURNRECESS'); ex('used family us-housing-bill-signing-july-2026','KXROADOUTCOME')
ex('used family toyota-rav4-2027-msrp alias (vehicle MSRP)','KX4RUNNERMSRP'); ex('used family tech-layoffs-2026-vs-2025 alias','KXCOMPANYLAYOFF')
ex('used family love-island-usa-s9-host alias (same show)','KXLIUSABOMBSHELL','KXLIUSACASAAMOR','KXLIUSAELIMINATION','KXLIUSAELIMINATIONW','KXLIUSAWINNERS')
ex('used South Africa macro families alias','KXSATRADEBAL'); ex('used China macro families alias','KXCHTRADEBAL')
ex('used family hondius-hantavirus alias','KXHANTACOUNT'); ex('used family global-space-launches-fall-2026 alias','KXLAUNCHCOUNTM')
ex('used family emmys-2026 alias','KXEMMYNOMS'); ex('used family vma-2026 alias','KXVMA','KXHOST'); ex('batch 2 manual exclusion: tony-awards alias','KXTONYAWARDS')
ex('used family nobel-science-and-literature-2026 alias','KXNOBELPHYSICS'); ex('senate-banking-clarity-markup alias','KXCLARITYVOTE','KXCRYPTOSTRUCTURE')
ex('fixed partial-batch Polymarket family trump-face-passport-2026','KXTRUMPPASSPORT'); ex('fixed partial-batch Polymarket family white-house-press-access-2026','KXWHPRESSBAN','KXWHPRESSBANCOURT')
ex('trump-admin departure / cabinet alias (batch 2 excluded KXTRUMPADMINLEAVE)','KXDRISCOLLOUT','KXDUFFYANNOUNCEOUT','KXJOINTRUMPADMIN')
ex('AI model/lab or OpenRouter/Vercel share alias','KXFRONTIER','KXAIPAUSE','KXOXALPHADEV','KXZAIVREQ','KXZAIVSPEND','KXAIFOOD')
ex('us-jobs / unemployment used families alias','KXADP','KXCHAICUTS'); ex('price/rate ticker','KX3MTBILL','KXCREDITC','KXIBONDFIX')
ex('used panama-canal weekly family alias','KXPANAMATRAFFIC'); ex('noise: daily data series','KXTRUFCCI','KXTRUFTSA'); ex('weather-driven','KXUSFLYCAN')
ex('GTA VI / Billboard / streaming families alias','KXMLABELSHARE','KXMOSTSTREAMED','KXTOPALBUMRECORD','KXALBUMDEBUT','KXSONGRELEASEDATE','KXSONGRELEASEDATEPC','KXVIDEOLENGTH','KXFEATURETRIPPIERED','KXTOPMOVIE','KXTVSTATSMOVIE','KXTVSTATSSHOW')
ex('sports or sports business','KXESPYS','KXFINALSATTEND','KXNBAATTEND','KXTRUMPNBAFINALS','KXTRUMPWORLDCUP','KXTRUMPATTEND','KXWCATTEND','KXWCATTENDSWIFT','KXWCFINALSONGS','KXWCFIRSTSONG','KXWCOCMEX','KXWCOCUSA','KXWCVIEWERSHIP','KXMEDIACOVERMADDEN','KXNBA2KCOVER','KXMEDIACOVEREAFC','KXATTENDUFC250')
ex('noise: celebrity sightings/attendance, influencer scores, travel counts','KXPERSONPUBLIC','KXPIZZASCORE9','KXWHITEPARTY','KXSIMIAMI','KXVANCENUMSTATES')
ex('noise: open math problem (batch 2 excluded KXRIEMANNRES)','KXMILLENNIUMNEXT')
ex('canada-elections-2026 and provincial/municipal families alias','KXKELOWNAMAYOR','KXMISSISSAUGAMAYOR','KXSURREYMAYOR','KXPRINCEGEORGEMAYOR','KXYORKSIMCOEBY')
ex('German municipal: alias of used goettingen mayoral family','KXOSNABRUCKMAYOR'); ex('uk-politics-2026 alias','KXABERDEENSOUTHBY','KXARBROATHBY','KXNEXTCHANCELLOR')
ex('new-zealand-general-election-2026 alias','KXGWWAIRARAPA','KXLUXONOUT'); ex('israel-legislative-election-2026 alias','KXISRSPEAKER')
fam('slovakia-leader-pension-referendum-2026','KXSLOVAKREF'); fam('cnbc-top-states-for-business-2026','KXTOPBUSINESS')
ex('used US housing families alias (existing-home price)','KXEXUSHOME'); ex('price/rate ticker','KXJETFUEL'); ex('us-midterms-2026 alias','KXSCRSENS1REXACT')
# Event-level overrides (batch 2 convention: one family per artist / per distinct House action)
fam('taylor-swift-new-album-2026','KXALBUMRELEASEDATE-NEWTAY','KXALBUMLENGTH'); fam('miley-cyrus-new-album-2026','KXALBUMRELEASEDATE-NEWMIL')
fam('pitbull-new-album-2026','KXALBUMRELEASEDATE-NEWPIT'); fam('drake-new-album-2026','KXALBUMRELEASEDATE-NEWDRA'); fam('future-the-real-me-release-2026','KXALBUMRELEASEDATE-REAFUT')
fam('lil-uzi-vert-birthday-album-2026','KXALBUMRELEASEDATEUZI'); fam('chuck-edwards-censure-vote-2026','KXEDWARDSCENSUREVOTES')
fam('house-expulsion-2026','KXHOUSEEXPEL','KXEXPELSWALWELLVOTES'); fam('house-contempt-of-congress-2026','KXHOUSECONTEMPTANY')
def kfam3(series,event): return K3.get(event) or K3.get(series)
