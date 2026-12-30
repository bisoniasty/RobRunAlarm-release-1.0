ROB RUN RAID ALARM — SETUP GUIDE
================================

Select the app language in the top-right menu. The instructions below are available
in Polish, English, Spanish, French, German and Russian.

POLSKI
------
1. Telefon — Android: zainstaluj aplikację „ntfy” z Google Play. iPhone: zainstaluj
   „ntfy” z App Store. Otwórz aplikację i zezwól na powiadomienia.
2. Utwórz własną, trudną do odgadnięcia nazwę tematu, np. ciąg losowych liter i cyfr.
   W aplikacji ntfy dodaj subskrypcję tego tematu na serwerze https://ntfy.sh.
   Nazwa tematu nie jest hasłem, ale każdy, kto ją pozna, może obserwować temat i
   wysyłać na niego wiadomości. Nie publikuj jej ani pliku config.json.
3. Na komputerze uruchom RobRunAlarm.exe. W polu Temat wpisz dokładnie tę samą nazwę,
   Serwer zostaw jako https://ntfy.sh, kliknij Zapisz, a potem Test ntfy.
   Najpierw sprawdź, czy test dotarł na telefon.
4. Otwórz Rob Run. Ustaw grę na wierzchu, nie minimalizuj jej i kliknij URUCHOM
   MONITORING. Włącz „Blokuj uśpienie podczas monitoringu”, jeśli komputer ma czuwać.
5. Zrzut obszaru: kliknij „Zrzut ROI (F8)”, zamknij podpowiedź, wróć do gry i naciśnij
   F8. Obraz zapisuje się w %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android: w ustawieniach systemu zezwól ntfy na powiadomienia, działanie w tle,
   autostart (jeśli jest dostępny) i użycie baterii „bez ograniczeń”. Nazwy opcji
   zależą od producenta telefonu. iPhone: w Ustawienia > Powiadomienia > ntfy włącz
   Dopuszczaj powiadomienia, dźwięki i ekran blokady. Sprawdź też tryb Skupienie.
   Priorytet ntfy 5 oznacza „pilny”, ale system może nadal wyciszyć alert.

ENGLISH
-------
1. Phone — Android: install “ntfy” from Google Play. iPhone: install “ntfy” from the
   App Store. Open it and allow notifications.
2. Choose a unique, hard-to-guess topic name, preferably random letters and numbers.
   In ntfy, subscribe to that topic on https://ntfy.sh. A topic name is not a password:
   anyone who learns it can read the topic and publish messages. Do not post it or
   config.json publicly.
3. On the PC, run RobRunAlarm.exe. Enter the exact same name in Topic, leave Server as
   https://ntfy.sh, click Save, then Test ntfy. Confirm the test arrives on the phone.
4. Open Rob Run, keep it in the foreground and do not minimize it, then click START
   MONITORING. Enable “Prevent sleep while monitoring” if the PC must stay awake.
5. To capture the monitored area, click “ROI snapshot (F8)”, dismiss the prompt, return
   to the game and press F8. The image is saved to %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android: allow ntfy notifications, background activity, autostart if available, and
   set battery use to Unrestricted. Menu names vary by phone maker. iPhone: in Settings
   > Notifications > ntfy, allow notifications, sounds and Lock Screen alerts. Check
   Focus settings too. ntfy priority 5 is urgent, but the OS may still silence it.

ESPAÑOL
-------
1. Teléfono — Android: instala “ntfy” desde Google Play. iPhone: instala “ntfy” desde
   App Store. Abre la app y permite las notificaciones.
2. Elige un nombre de tema único y difícil de adivinar, mejor con letras y números
   aleatorios. En ntfy, suscríbete a ese tema en https://ntfy.sh. El nombre no es una
   contraseña: quien lo conozca puede leer el tema y publicar mensajes. No lo publiques
   ni compartas config.json.
3. En el PC, abre RobRunAlarm.exe. Escribe el mismo nombre en Tema, deja Servidor como
   https://ntfy.sh, pulsa Guardar y después Probar ntfy. Comprueba que llegue el aviso.
4. Abre Rob Run, mantenlo en primer plano y no lo minimices; después pulsa INICIAR
   MONITOREO. Activa “Evitar suspensión durante el monitoreo” si el PC debe seguir activo.
5. Para capturar el área vigilada, pulsa “Captura ROI (F8)”, cierra el aviso, vuelve al
   juego y pulsa F8. La imagen se guarda en %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android: permite las notificaciones y la actividad en segundo plano de ntfy, activa
   el inicio automático si existe y configura la batería como “sin restricciones”. Los
   nombres cambian según el fabricante. iPhone: en Ajustes > Notificaciones > ntfy,
   permite avisos, sonidos y pantalla bloqueada. Revisa también Concentración. Prioridad
   5 es urgente, pero el sistema aún puede silenciarla.

FRANÇAIS
--------
1. Téléphone — Android : installez « ntfy » depuis Google Play. iPhone : installez
   « ntfy » depuis l’App Store. Ouvrez l’application et autorisez les notifications.
2. Choisissez un nom de sujet unique et difficile à deviner, idéalement une suite
   aléatoire de lettres et de chiffres. Dans ntfy, abonnez-vous à ce sujet sur
   https://ntfy.sh. Ce nom n’est pas un mot de passe : toute personne qui le connaît
   peut lire le sujet et y publier. Ne le publiez pas et ne partagez pas config.json.
3. Sur le PC, lancez RobRunAlarm.exe. Saisissez exactement le même nom dans Sujet,
   gardez Serveur sur https://ntfy.sh, cliquez sur Enregistrer puis Tester ntfy.
   Vérifiez que le test arrive sur le téléphone.
4. Ouvrez Rob Run, gardez le jeu au premier plan sans le réduire, puis cliquez sur
   DÉMARRER LA SURVEILLANCE. Activez l’option empêchant la veille si le PC doit rester actif.
5. Pour capturer la zone surveillée, cliquez sur « Capture ROI (F8) », fermez l’avis,
   revenez au jeu et appuyez sur F8. L’image est enregistrée dans
   %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android : autorisez les notifications et l’activité en arrière-plan de ntfy, activez
   le démarrage automatique si disponible et choisissez une batterie sans restriction.
   iPhone : dans Réglages > Notifications > ntfy, autorisez les alertes, les sons et
   l’écran verrouillé. Vérifiez aussi Concentration. La priorité 5 est urgente, mais
   le système peut quand même couper le son.

DEUTSCH
-------
1. Telefon — Android: Installiere „ntfy“ über Google Play. iPhone: Installiere „ntfy“
   aus dem App Store. Öffne die App und erlaube Mitteilungen.
2. Wähle einen eindeutigen, schwer zu erratenden Themennamen, am besten zufällige
   Buchstaben und Zahlen. Abonniere dieses Thema in ntfy auf https://ntfy.sh. Der
   Themenname ist kein Passwort: Wer ihn kennt, kann das Thema lesen und Nachrichten
   senden. Veröffentliche ihn und config.json nicht.
3. Starte am PC RobRunAlarm.exe. Trage denselben Namen bei Thema ein, lasse Server auf
   https://ntfy.sh und klicke Speichern, dann ntfy testen. Prüfe, ob die Testmeldung ankommt.
4. Öffne Rob Run, lasse das Spiel im Vordergrund und minimiere es nicht. Klicke dann
   ÜBERWACHUNG STARTEN. Aktiviere „Ruhezustand während der Überwachung verhindern“.
5. Für eine Aufnahme des überwachten Bereichs klicke „ROI-Aufnahme (F8)“, schließe den
   Hinweis, wechsle zurück ins Spiel und drücke F8. Gespeichert wird unter
   %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android: Erlaube ntfy Mitteilungen und Hintergrundaktivität, aktiviere Autostart falls
   verfügbar und setze Akkuverbrauch auf „Uneingeschränkt“. iPhone: unter Einstellungen
   > Mitteilungen > ntfy Mitteilungen, Töne und Sperrbildschirm erlauben. Prüfe Fokus.
   Priorität 5 ist dringend, kann vom Betriebssystem aber trotzdem stummgeschaltet werden.

РУССКИЙ
-------
1. Телефон — Android: установите «ntfy» из Google Play. iPhone: установите «ntfy» из
   App Store. Откройте приложение и разрешите уведомления.
2. Выберите уникальное и трудноугадываемое имя темы, лучше случайный набор букв и цифр.
   В ntfy подпишитесь на эту тему на сервере https://ntfy.sh. Имя темы — не пароль:
   любой, кто его узнает, сможет читать тему и отправлять сообщения. Не публикуйте имя
   темы и файл config.json.
3. На компьютере запустите RobRunAlarm.exe. Введите то же имя в поле «Тема», оставьте
   сервер https://ntfy.sh, нажмите «Сохранить», затем «Тест ntfy». Убедитесь, что
   тестовое уведомление пришло на телефон.
4. Запустите Rob Run, оставьте игру на переднем плане и не сворачивайте её. Нажмите
   «ЗАПУСТИТЬ МОНИТОРИНГ». Включите запрет сна компьютера во время мониторинга.
5. Для снимка области нажмите «Снимок ROI (F8)», закройте подсказку, вернитесь в игру
   и нажмите F8. Файл появится в %LOCALAPPDATA%\RobRunAlarm\debug_roi.png.
6. Android: разрешите ntfy уведомления, работу в фоне и автозапуск, если он доступен;
   для батареи выберите режим без ограничений. iPhone: в Настройки > Уведомления > ntfy
   разрешите уведомления, звук и экран блокировки. Проверьте режимы Фокусирования.
   Приоритет 5 — срочный, но система всё равно может отключить звук.

TROUBLESHOOTING / ROZWIĄZYWANIE PROBLEMÓW
-----------------------------------------
- If Test ntfy does not arrive, verify that the topic and server match on the phone and PC.
- Keep Rob Run visible and focused. The monitor cannot inspect the game while it is minimized,
  covered by another window or the PC is asleep.
- The clean release ZIP intentionally contains no config.json. The app creates its own config
  after you save settings. Never commit that file to a public repository because it contains
  your ntfy topic.
