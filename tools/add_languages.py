"""Add French, Portuguese, Spanish and German (and list Korean) in app-patched.

    python tools\\add_languages.py

Reads app-patched\\Text\\en\\text.xml, writes Text\\{fr,pt,es,de}\\text.xml in the same
format (UTF-16 LE + BOM, CRLF) and adds the languages to Cfg.ini. Re-runnable.
Strings not in the table below (empty ones, "FN+1", "ms", ...) stay in English.
"""
import re
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / 'app-patched'
LANGS = [('fr', 'Français'), ('pt', 'Português'), ('es', 'Español'), ('de', 'Deutsch')]
EXTRA = [('Korean', '한국어')]  # folder already shipped with the app, just not listed

# tag | fr | pt | es | de
T = r"""
tc_config|Profil|Perfil|Perfil|Profil
tc_exit|Quitter|Sair|Salir|Beenden
tc_ok|OK|OK|Aceptar|OK
tc_restore|Réinitialiser|Repor|Restablecer|Zurücksetzen
tc_cancel|Annuler|Cancelar|Cancelar|Abbrechen
tc_apply|Enregistrer|Guardar|Guardar|Speichern
tc_tap_tips|Appuyez sur FN+W pour passer le clavier en mode Windows|Prima FN+W para mudar o teclado para o modo Windows|Pulsa FN+W para cambiar el teclado al modo Windows|Drücke FN+W, um die Tastatur in den Windows-Modus zu schalten
tc_update1|Nouveau firmware détecté. Voulez-vous le mettre à jour ? (Rebranchez le clavier après la mise à jour)|Novo firmware detetado. Pretende atualizá-lo? (Volte a ligar o teclado após a atualização)|Se ha detectado un nuevo firmware. ¿Quieres actualizarlo? (Vuelve a conectar el teclado después de actualizar)|Neue Firmware gefunden. Jetzt aktualisieren? (Tastatur danach neu einstecken)
tc_update2|Une nouvelle version du pilote est disponible. Mettre à jour maintenant ?|Está disponível uma nova versão do controlador. Atualizar agora?|Hay una nueva versión del controlador. ¿Actualizar ahora?|Eine neue Treiberversion ist verfügbar. Jetzt aktualisieren?
tc_update3|Le logiciel est à jour.|O software está atualizado.|El software está actualizado.|Die Software ist auf dem neuesten Stand.
tc_update4|Téléchargement|A transferir|Descargando|Wird heruntergeladen
tc_update5|Erreur de mise à jour|Erro de atualização|Error de actualización|Aktualisierungsfehler
tc_update6|Mise à jour du firmware|Atualização do firmware|Actualización del firmware|Firmware-Update
tc_update7|Mise à jour du pilote|Atualização do controlador|Actualización del controlador|Treiber-Update
tc_macro_msg1|Nouveau dossier|Nova pasta|Nueva carpeta|Neuer Ordner
tc_macro_msg2|Nouvelle macro|Nova macro|Nueva macro|Neues Makro
tc_macro_msg3|Saisissez un nom|Introduza um nome|Introduce un nombre|Namen eingeben
tc_macro_msg4|Enregistrer|Gravar|Grabar|Aufnehmen
tc_macro_msg5|Arrêter|Parar|Detener|Stopp
tc_macro_msg6|Supprimer|Eliminar|Eliminar|Löschen
tc_macro_msg7|Touche|Tecla|Tecla|Taste
tc_macro_msg8|Modifier|Editar|Editar|Bearbeiten
tc_macro_msg9|Éditeur de macro|Editor de macros|Editor de macros|Makro-Editor
tc_macro_msg10|Début|Início|Inicio|Start
tc_macro_msg11|Durée d'appui|Tempo de pressão|Tiempo de pulsación|Haltedauer
tc_macro_msg12|Fin|Fim|Fin|Ende
tc_macro_msg13|Échelle|Escala|Escala|Skalierung
tc_macro_msg14|Aperçu|Pré-visualizar|Vista previa|Vorschau
tc_macro_msg15|Aucune macro pour l'instant. Cliquez pour en créer une|Ainda não há macros. Clique para criar|Aún no hay macros. Haz clic para crear una|Noch keine Makros. Klicken zum Erstellen
tc_macro_msg16|Insérer|Inserir|Insertar|Einfügen
tc_macro_msg17|Nombre de répétitions|Número de repetições|Número de repeticiones|Wiederholungen
tc_macro_msg18|Répéter tant que la touche est maintenue|Repetir até soltar a tecla|Repetir hasta soltar la tecla|Wiederholen bis die Taste losgelassen wird
tc_macro_msg19|Répéter jusqu'à l'appui d'une touche|Repetir até premir qualquer tecla|Repetir hasta pulsar cualquier tecla|Wiederholen bis eine Taste gedrückt wird
tc_macro_msg20|Déplacement X|Movimento X|Movimiento X|X-Bewegung
tc_macro_msg21|Déplacement Y|Movimento Y|Movimiento Y|Y-Bewegung
tc_macro_msg22|Délai|Atraso|Retardo|Verzögerung
tc_macro_msg23|Double-cliquez pour modifier l'élément|Faça duplo clique para editar o item|Haz doble clic para editar el elemento|Doppelklicken zum Bearbeiten
tc_macro_msg24|Même heure de début détectée|Foi detetado o mesmo tempo de início|Se ha detectado el mismo tiempo de inicio|Gleiche Startzeit erkannt
tc_macro_msg25|Nouveau sous-dossier|Nova subpasta|Nueva subcarpeta|Neuer Unterordner
tc_PL|Lecture/Pause|Reproduzir/Pausa|Reproducir/Pausa|Wiedergabe/Pause
tc_stop|Arrêt|Parar|Detener|Stopp
tc_pre_media|Précédent|Anterior|Anterior|Zurück
tc_next_media|Suivant|Seguinte|Siguiente|Weiter
tc_vol_up|Volume +|Volume +|Volumen +|Lautstärke +
tc_vol_dw|Volume -|Volume -|Volumen -|Lautstärke -
tc_mute|Muet|Silenciar|Silenciar|Stumm
tc_briup|Écran +|Ecrã +|Pantalla +|Bildschirm +
tc_bridn|Écran -|Ecrã -|Pantalla -|Bildschirm -
tc_kbmedia_mail|E-mail|E-mail|Correo|E-Mail
tc_kbmedia_main|Page d'accueil|Página inicial|Página de inicio|Startseite
tc_kbmedia_explore|Ce PC|Este PC|Este equipo|Dieser PC
tc_kbmedia_cal|Calculatrice|Calculadora|Calculadora|Rechner
tc_kbmedia_favor|Favoris|Favoritos|Favoritos|Favoriten
tc_kbmedia_msel|Lecteur multimédia|Leitor multimédia|Reproductor multimedia|Mediaplayer
tc_click|Clic gauche|Botão esquerdo|Botón izquierdo|Linke Taste
tc_menu|Clic droit|Botão direito|Botón derecho|Rechte Taste
tc_middle|Clic du milieu|Botão do meio|Botón central|Mittlere Taste
tc_forward|Suivant|Avançar|Adelante|Vorwärts
tc_back|Précédent|Retroceder|Atrás|Zurück
tc_scrollup|Défiler vers le haut|Deslocar para cima|Desplazar arriba|Nach oben scrollen
tc_scrolldown|Défiler vers le bas|Deslocar para baixo|Desplazar abajo|Nach unten scrollen
tc_dclick|Double-clic|Duplo clique|Doble clic|Doppelklick
tc_mac_def|Macro|Macro|Macro|Makro
tc_key_off|Désactiver|Desativar|Desactivar|Deaktivieren
tc_msg1|Général|Geral|General|Allgemein
tc_msg2|Modèle|Modelo|Modelo|Modell
tc_msg3|Version du firmware|Versão do firmware|Versión del firmware|Firmware-Version
tc_msg4|Version du logiciel|Versão do software|Versión del software|Software-Version
tc_msg5|Batterie|Bateria|Batería|Akku
tc_msg6|En cliquant sur le bouton X|Ao clicar no botão X|Al hacer clic en el botón X|Beim Klick auf X
tc_msg7|Quitter|Sair|Salir|Beenden
tc_msg8|Réduire dans la zone de notification|Minimizar para a área de notificação|Minimizar en la bandeja del sistema|In den Infobereich minimieren
tc_msg9|Périphérique|Dispositivo|Dispositivo|Gerät
tc_msg10|Langue|Idioma|Idioma|Sprache
tc_msg11|Lancement au démarrage|Iniciar com o Windows|Iniciar con Windows|Autostart
tc_msg12|ON|LIGADO|ON|EIN
tc_msg13|OFF|DESLIGADO|OFF|AUS
tc_msg14|Couleur personnalisée|Cor personalizada|Color personalizado|Eigene Farbe
tc_msg15|Ajouter|Adicionar|Añadir|Hinzufügen
tc_msg16|Voulez-vous vraiment supprimer ?|Tem a certeza de que pretende eliminar?|¿Seguro que quieres eliminarlo?|Wirklich löschen?
tc_msg17|Voulez-vous vraiment réinitialiser ?|Tem a certeza de que pretende repor?|¿Seguro que quieres restablecerlo?|Wirklich zurücksetzen?
tc_msg18|Attribution des touches|Atribuição de teclas|Asignación de teclas|Tastenbelegung
tc_msg19|Nombre maximal de macros atteint|Foi atingido o número máximo de macros|Se ha alcanzado el número máximo de macros|Maximale Anzahl an Makros erreicht
tc_msg20|Rechercher automatiquement les mises à jour|Procurar atualizações automaticamente|Buscar actualizaciones automáticamente|Automatisch nach Updates suchen
tc_msg21|Restaurer les paramètres d'usine|Repor as definições de fábrica|Restablecer los ajustes de fábrica|Auf Werkseinstellungen zurücksetzen
tc_msg22|Luminosité|Brilho|Brillo|Helligkeit
tc_msg23|Vitesse|Velocidade|Velocidad|Geschwindigkeit
tc_msg24|Couleur|Cor|Color|Farbe
tc_msg25|Multicolore|Multicolor|Multicolor|Bunt
tc_msg26|Profil|Perfil|Perfil|Profil
tc_msg27|Profil|Perfil|Perfil|Profil
tc_msg28|Commandes|Comandos|Comandos|Befehle
tc_msg29|Clavier|Teclado|Teclado|Tastatur
tc_msg30|Souris|Rato|Ratón|Maus
tc_msg31|Multimédia|Multimédia|Multimedia|Multimedia
tc_msg32|Combinaison de touches|Combinação de teclas|Combinación de teclas|Tastenkombination
tc_msg33|Saisissez une touche ou une combinaison de touches|Introduza uma tecla ou combinação de teclas|Introduce una tecla o combinación de teclas|Taste oder Tastenkombination eingeben
tc_msg34|En mode sans fil, le clavier se met en veille après la durée d'inactivité définie|No modo sem fios, o teclado entra em suspensão após o tempo de inatividade definido|En modo inalámbrico, el teclado entra en reposo tras el tiempo de inactividad indicado|Im Funkmodus geht die Tastatur nach der eingestellten Leerlaufzeit in den Ruhezustand
tc_msg35|Veuillez connecter votre périphérique.|Ligue o seu dispositivo.|Conecta tu dispositivo.|Bitte Gerät anschließen.
tc_msg36|Seconde|Segundo|Segundo|Sekunde
tc_msg37|Min|Min|Min|Min
tc_msg39|Renommer|Mudar o nome|Cambiar nombre|Umbenennen
tc_msg40|Importer|Importar|Importar|Importieren
tc_msg41|Exporter|Exportar|Exportar|Exportieren
tc_msg42|Copier|Copiar|Copiar|Kopieren
tc_msg43|Saisissez une touche|Introduza uma tecla|Introduce una tecla|Taste eingeben
tc_msg44|Le périphérique est en veille ou déconnecté|O dispositivo está em suspensão ou desligado|El dispositivo está en reposo o desconectado|Gerät im Ruhezustand oder getrennt
tc_msg45|Infos du périphérique|Informações do dispositivo|Información del dispositivo|Geräteinfo
tc_msg46|Langue|Idioma|Idioma|Sprache
tc_msg47|Démarrage|Arranque|Inicio|Autostart
tc_msg48|Quitter|Sair|Salir|Beenden
tc_msg49|Veille|Suspensão|Reposo|Ruhezustand
tc_msg50|Réinitialiser|Repor|Restablecer|Zurücksetzen
tc_msg51|Mettre à jour|Atualizar|Actualizar|Aktualisieren
tc_msg52|Veuillez patienter...|Aguarde...|Espera...|Bitte warten...
tc_msg53|Erreur de réglage : périphérique occupé ou interférences sans fil, réessayez plus tard|Erro de definição: dispositivo ocupado ou interferência sem fios, tente mais tarde|Error de ajuste: dispositivo ocupado o interferencia inalámbrica, inténtalo más tarde|Einstellungsfehler: Gerät beschäftigt oder Funkstörung, bitte später erneut versuchen
tc_msg54|Anti-rebond|Anti-ressalto|Antirrebote|Entprellung
tc_msg55|Niveau|Nível|Nivel|Stufe
tc_cmd1|Fermer la fenêtre|Fechar janela|Cerrar ventana|Fenster schließen
tc_cmd2|Verrouiller l'ordinateur|Bloquear computador|Bloquear equipo|Computer sperren
tc_cmd3|Exécuter|Executar|Ejecutar|Ausführen
tc_cmd4|Afficher le bureau|Mostrar ambiente de trabalho|Mostrar escritorio|Desktop anzeigen
tc_cmd5|Zoom avant|Ampliar|Acercar|Vergrößern
tc_cmd6|Zoom arrière|Reduzir|Alejar|Verkleinern
tc_cmd7|Gestionnaire des tâches|Gestor de tarefas|Administrador de tareas|Task-Manager
tc_cmd8|Annuler|Anular|Deshacer|Rückgängig
tc_cmd9|Enregistrer|Guardar|Guardar|Speichern
tc_cmd11|Verrouiller Win|Bloquear Win|Bloquear Win|Win sperren
tc_cmd12|Verrouiller le clavier|Bloquear teclado|Bloquear teclado|Tastatur sperren
tc_cmd13|Réinitialiser|Repor|Restablecer|Zurücksetzen
tc_ms1|Niveaux DPI|Níveis de DPI|Niveles de DPI|DPI-Stufen
tc_ms2|Verrouillage DPI|Bloqueio de DPI|Bloqueo de DPI|DPI-Sperre
tc_ms3|Triple clic|Triplo clique|Triple clic|Dreifachklick
tc_ms4|Éclairage ON/OFF|Iluminação ligada/desligada|Iluminación ON/OFF|Beleuchtung EIN/AUS
tc_ms5|Changer d'effet|Mudar efeito|Cambiar efecto|Effekt wechseln
tc_ms6|Changer le taux d'interrogation|Mudar taxa de sondagem|Cambiar tasa de sondeo|Abfragerate wechseln
tc_ms7|Changer de mode|Mudar modo|Cambiar modo|Modus wechseln
tc_ms8|Boucle DPI|Ciclo de DPI|Ciclo de DPI|DPI-Schleife
tc_ms9|Touche de tir|Tecla de disparo|Tecla de disparo|Feuertaste
tc_ms10|Répétitions ( 0-255 )|Repetições ( 0-255 )|Repeticiones ( 0-255 )|Wiederholungen ( 0-255 )
tc_ms11|Intervalle ( 5-255 )|Intervalo ( 5-255 )|Intervalo ( 5-255 )|Intervall ( 5-255 )
tc_ms12|Remarque : plus l'intervalle est petit, plus la frappe est rapide.|Nota: quanto menor o intervalo, mais rápido o toque.|Nota: cuanto menor sea el intervalo, más rápida será la pulsación.|Hinweis: Je kleiner das Intervall, desto schneller der Anschlag.
tc_ms13|Taux d'interrogation|Taxa de sondagem|Tasa de sondeo|Abfragerate
tc_ms14|X/Y indépendants|X/Y independentes|X/Y independientes|X/Y getrennt
tc_ms15|Au moins un bouton doit être configuré en « clic »|Pelo menos um botão tem de estar configurado como "clique"|Al menos un botón debe estar configurado como "clic"|Mindestens eine Taste muss als „Klick“ belegt sein
tc_ms16|Éclairage|Iluminação|Iluminación|Beleuchtung
tc_ms17|Direction|Direção|Dirección|Richtung
tc_ms18|Sensibilité de la souris|Sensibilidade do rato|Sensibilidad del ratón|Mausempfindlichkeit
tc_ms19|Améliorer la précision du pointeur|Melhorar a precisão do ponteiro|Mejorar la precisión del puntero|Zeigerpräzision verbessern
tc_ms20|Vitesse de défilement|Velocidade de deslocamento|Velocidad de desplazamiento|Scrollgeschwindigkeit
tc_ms21|Défiler d'une page|Deslocar uma página|Desplazar una página|Eine Seite scrollen
tc_ms22|Vitesse du double-clic|Velocidade do duplo clique|Velocidad del doble clic|Doppelklick-Geschwindigkeit
tc_ms23|Anti-rebond|Anti-ressalto|Antirrebote|Entprellung
tc_ms_led1|Flux multicolore|Fluxo multicolor|Flujo multicolor|Bunter Strom
tc_ms_led2|Fixe|Fixo|Fijo|Statisch
tc_ms_led3|Respiration|Respiração|Respiración|Atmen
tc_ms_led4|Traînée multicolore|Rasto multicolor|Estela multicolor|Bunter Schweif
tc_ms_led5|Néon|Néon|Neón|Neon
tc_ms_led6|Multicolore fixe|Multicolor fixo|Multicolor fijo|Bunt statisch
tc_ms_led7|Clignotement|Piscar|Parpadeo|Flackern
tc_ms_led8|Étoiles scintillantes|Estrelas cintilantes|Estrellas brillantes|Funkelnde Sterne
tc_ms_led9|Vague|Onda|Onda|Welle
tc_ms_led10|LED éteintes|LED desligados|LED apagados|LED aus
tc_kb1|Effet lumineux|Efeito de luz|Efecto de luz|Lichteffekt
tc_kb2|Sélectionnez d'abord une touche|Selecione primeiro uma tecla|Selecciona primero una tecla|Bitte zuerst eine Taste wählen
tc_kb3|Groupe de couleurs|Grupo de cores|Grupo de colores|Farbgruppe
tc_kb4|Maintenez le bouton gauche et déplacez la souris pour sélectionner plusieurs touches|Mantenha o botão esquerdo premido e mova o rato para selecionar várias teclas|Mantén pulsado el botón izquierdo y mueve el ratón para seleccionar varias teclas|Linke Maustaste gedrückt halten und ziehen, um mehrere Tasten zu wählen
tc_kb5|Par défaut|Predefinição|Predeterminado|Standard
tc_kb8|Appui|Toque|Toque|Tippen
tc_kb9|Par défaut|Predefinição|Predeterminado|Standard
tc_kb10|Actuel|Atual|Actual|Aktuell
tc_kb11|Aucune fonction de touche sélectionnée|Nenhuma função de tecla selecionada|No hay ninguna función de tecla seleccionada|Keine Tastenfunktion gewählt
tc_kb12|Sensibilité|Sensibilidade|Sensibilidad|Empfindlichkeit
tc_kb13|Réinitialiser la touche|Repor tecla|Restablecer tecla|Taste zurücksetzen
tc_kb_led1|Fixe|Fixo|Fijo|Statisch
tc_kb_led2|Respiration|Respiração|Respiración|Atmen
tc_kb_led3|Arc-en-ciel|Arco-íris|Arcoíris|Regenbogen
tc_kb_led4|Éclair fugace|Flash fugaz|Destello fugaz|Aufblitzen
tc_kb_led5|Gouttes de pluie|Gotas de chuva|Gotas de lluvia|Regentropfen
tc_kb_led6|Roue arc-en-ciel|Roda arco-íris|Rueda arcoíris|Regenbogenrad
tc_kb_led7|Ondulations brillantes|Ondulações brilhantes|Ondas brillantes|Leuchtende Wellen
tc_kb_led8|Étoiles scintillantes|Estrelas cintilantes|Estrellas brillantes|Funkelnde Sterne
tc_kb_led9|Ombre qui disparaît|Sombra a desaparecer|Sombra que desaparece|Verblassender Schatten
tc_kb_led10|Serpent rétro|Serpente retro|Serpiente retro|Retro-Schlange
tc_kb_led11|Flux néon|Fluxo néon|Flujo neón|Neonstrom
tc_kb_led12|Réaction|Reação|Reacción|Reaktion
tc_kb_led13|Onde sinusoïdale|Onda sinusoidal|Onda sinusoidal|Sinuswelle
tc_kb_led14|Balayage|Varrimento|Barrido|Scannen
tc_kb_led15|Moulin à vent|Moinho rotativo|Molino giratorio|Windmühle
tc_kb_led16|Cascade multicolore|Cascata multicolor|Cascada multicolor|Bunter Wasserfall
tc_kb_led17|Éclosion|Florescer|Floración|Erblühen
tc_kb_led18|Tempête tournante|Tempestade rotativa|Tormenta giratoria|Wirbelsturm
tc_kb_led19|Personnalisé|Personalizado|Personalizado|Benutzerdefiniert
tc_kb_led20|Éteint|Desligado|Apagado|Aus
tc_music1|Musique|Música|Música|Musik
tc_music2|Gain|Ganho|Ganancia|Verstärkung
tc_music3|L'éclairage du clavier suit le rythme du son du système|A luz do teclado acompanha o ritmo do som do sistema|La luz del teclado sigue el ritmo del sonido del sistema|Die Tastaturbeleuchtung folgt dem Rhythmus des Systemklangs
tc_music4|Couleur|Cor|Color|Farbe
tc_music5|Multicolore|Multicolor|Multicolor|Bunt
tc_music6|ON|LIGADO|ON|EIN
tc_music7|OFF|DESLIGADO|OFF|AUS
tc_music8|Effet|Efeito|Efecto|Effekt
tc_music9|Fluidité|Suavidade|Suavidad|Glättung
tc_music_mode1|Danse audio - doux|Dança áudio - suave|Danza de audio - suave|Audio-Tanz - sanft
tc_music_mode2|Éblouissant - rock|Deslumbrante - rock|Deslumbrante - rock|Blendend - Rock
tc_music_mode3|Nuages et neige - normal|Nuvens e neve - normal|Nubes y nieve - normal|Wolken und Schnee - normal
tc_music_mode4|Champ lumineux - voix|Campo de luz - voz|Campo de luz - voz|Lichtfeld - Stimme
tc_music_mode5|Ruisseau - normal|Riacho - normal|Arroyo - normal|Bach - normal
tc_music_mode6|Éclosion - passion|Florescer - paixão|Floración - pasión|Erblühen - Leidenschaft
tc_music_mode7|Perles sur jade - rock|Pérolas no jade - rock|Perlas sobre jade - rock|Perlen auf Jade - Rock
tc_music_mode8|Nuages et lune - passion|Nuvens e lua - paixão|Nubes y luna - pasión|Wolken und Mond - Leidenschaft
tc_music_mode9|Montagnes et rivières - normal|Montanhas e rios - normal|Montañas y ríos - normal|Berge und Flüsse - normal
tc_music_mode10|Pluie fine - normal|Chuva fina - normal|Lluvia fina - normal|Nieselregen - normal
tc_music_mode11|Galop|Galope|Galope|Galopp
"""


def xml_escape(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def main():
    table = {}
    for line in T.strip().splitlines():
        tag, *vals = line.split('|')
        assert len(vals) == len(LANGS), line
        table[tag] = vals

    en = (APP / 'Text' / 'en' / 'text.xml').read_bytes().decode('utf-16')
    tags = set(re.findall(r'<(tc_\w+)>', en))
    unknown = set(table) - tags
    assert not unknown, f'tags not in en/text.xml: {unknown}'

    for i, (code, _name) in enumerate(LANGS):
        def sub(m, i=i):
            tag = m.group(1)
            return f'<{tag}>{xml_escape(table[tag][i])}</{tag}>' if tag in table else m.group(0)
        out = re.sub(r'<(tc_\w+)>[^<]*</\1>', sub, en)
        d = APP / 'Text' / code
        d.mkdir(exist_ok=True)
        (d / 'text.xml').write_bytes(b'\xff\xfe' + out.lstrip('﻿').encode('utf-16-le'))
        print(f'Text\\{code}\\text.xml: {sum(t in table for t in tags)}/{len(tags)} strings translated')

    cfg_path = APP / 'Cfg.ini'
    cfg = cfg_path.read_bytes().decode('utf-16')
    cfg = re.sub(r'\r\nLang\d+=[^\r\n]*', '', cfg)  # drop old Lang lines, re-add in order
    langs = [('English', 'en'), ('简体中文', 'sc')] + [(n, c) for c, n in LANGS] + [(n, c) for c, n in EXTRA]
    block = ''.join(f'\r\nLang{i}={n},{c}' for i, (n, c) in enumerate(langs, 1))
    cfg = re.sub(r'(\r\npt\w*=[^\r\n]*)', r'\1\r\n' + block.replace('\\', '\\\\'), cfg, count=1) \
        if re.search(r'\r\nptNavi=', cfg) else cfg.rstrip() + '\r\n' + block
    cfg_path.write_bytes(b'\xff\xfe' + cfg.lstrip('﻿').encode('utf-16-le'))
    print('Cfg.ini languages:', ', '.join(c for _, c in langs))


if __name__ == '__main__':
    main()
