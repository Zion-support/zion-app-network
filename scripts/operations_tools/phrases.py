"""Parallel text, one line per language in the order below."""
LANGS = ('en', 'pt', 'es', 'fr', 'de')
SLUGS = dict(cpu='ai-infrastructure-monitor', sla='sla-forecast-guardian',
             capacity='ai-capacity-planner', health='managed-it-health-check',
             carbon='website-carbon-estimator', context='zion-context-window-planner')


def rows(text):
    data = [line.split('|') for line in text.strip().splitlines()]
    assert len(data) == len(LANGS) and len({len(line) for line in data}) == 1
    assert all(part.strip() == part and part for line in data for part in line)
    return dict(zip(LANGS, data))


UI = rows("""
IT planning|Try the example|Reset|Your figures stay in this tab. The example uses fictional data.|Check the highlighted field and its limits.|How it works|Related tools|Enable JavaScript for calculations. You can still read the example below.|Result|Choose an answer|Calculate|Complete all ten answers.|points|Year
Planejamento de TI|Usar o exemplo|Reiniciar|Os dados ficam nesta aba. O exemplo usa valores fictícios.|Verifique o campo destacado e os limites indicados.|Como funciona|Ferramentas relacionadas|Ative o JavaScript para calcular. O exemplo abaixo continua disponível.|Resultado|Selecione uma resposta|Calcular|Responda às dez perguntas.|pontos|Ano
Planificación de TI|Usar el ejemplo|Restablecer|Los datos se quedan en esta pestaña. El ejemplo usa datos ficticios.|Revisa el campo destacado y sus límites.|Cómo funciona|Herramientas relacionadas|Activa JavaScript para calcular. Puedes leer el ejemplo a continuación.|Resultado|Elige una respuesta|Calcular|Responde las diez preguntas.|puntos|Año
Planification informatique|Essayer l’exemple|Réinitialiser|Les données restent dans cet onglet. L’exemple utilise des valeurs fictives.|Vérifiez le champ en surbrillance et les limites indiquées.|Mode de calcul|Outils associés|Activez JavaScript pour calculer. L’exemple reste lisible ci-dessous.|Résultat|Choisissez une réponse|Calculer|Répondez aux dix questions.|points|Année
IT-Planung|Beispiel laden|Zurücksetzen|Die Angaben bleiben in diesem Tab. Das Beispiel verwendet fiktive Daten.|Prüfen Sie das markierte Feld und die angegebenen Grenzen.|Berechnung|Passende Werkzeuge|Aktivieren Sie JavaScript zur Berechnung. Das Beispiel unten bleibt lesbar.|Ergebnis|Antwort wählen|Berechnen|Beantworten Sie alle zehn Fragen.|Punkte|Jahr
""")

# Title, lead, worked example, method, result label, feedback for each outcome.
COPY = {}
COPY['cpu'] = rows("""
Check a CPU spike|How far is the latest reading from the usual load? Compare readings from similar periods.|At 92% versus a 45% average and an 8-point standard deviation, the reading is 5.88 standard deviations above average. Check when the spike began.|Subtract the mean from the reading and divide by the standard deviation. We flag upward deviations above 2 and 3. A single reading cannot identify a cause.|Z-score|No upward alert. Check other signals if users report slowness.|Watch the next few samples and compare response times.|Large spike. Check the timeline and impact before changing anything.
Avalie um pico de CPU|Quanto a leitura atual se afasta da carga habitual? Compare períodos semelhantes.|Com 92% de uso, média de 45% e desvio padrão de 8 pontos, a leitura fica 5,88 desvios acima da média. Confira quando o pico começou.|Subtraia a média da leitura e divida pelo desvio padrão. Os alertas de alta usam os limites de 2 e 3 desvios. Uma leitura isolada não identifica a causa.|Escore Z|Sem alerta de alta. Se houver lentidão, confira outros indicadores.|Acompanhe as próximas leituras e compare os tempos de resposta.|Pico acentuado. Confira a sequência dos eventos e o impacto antes de fazer alterações.
Evalúa un pico de CPU|¿Cuánto se aleja la lectura actual de la carga habitual? Compara periodos similares.|Con un uso del 92 %, una media del 45 % y una desviación típica de 8 puntos, la lectura supera la media en 5,88 desviaciones. Revisa cuándo empezó el pico.|Resta la media a la lectura y divide por la desviación típica. Los umbrales de subida son 2 y 3 desviaciones. Una lectura aislada no identifica la causa.|Puntuación Z|Sin alerta de subida. Si hay lentitud, comprueba otros indicadores.|Observa las próximas lecturas y compara los tiempos de respuesta.|Pico pronunciado. Comprueba la cronología y el impacto antes de hacer cambios.
Évaluer un pic de processeur|La charge actuelle est-elle inhabituelle ? Comparez des périodes similaires.|Avec une charge de 92 %, une moyenne de 45 % et un écart type de 8 points, la mesure dépasse la moyenne de 5,88 écarts types. Vérifiez le début du pic.|Soustrayez la moyenne de la mesure et divisez par l’écart type. Les seuils de hausse sont de 2 et 3 écarts types. Une mesure isolée ne donne pas la cause.|Score Z|Aucune alerte de hausse. En cas de lenteur, vérifiez les autres indicateurs.|Surveillez les prochaines mesures et comparez les temps de réponse.|Pic important. Vérifiez la chronologie et les effets avant toute modification.
CPU-Spitzen prüfen|Wie stark weicht die aktuelle Last vom üblichen Wert ab? Vergleichen Sie ähnliche Zeiträume.|Bei 92 % Last, 45 % Mittelwert und 8 Prozentpunkten Standardabweichung liegt der Wert 5,88 Standardabweichungen über dem Mittelwert. Prüfen Sie den Beginn der Spitze.|Ziehen Sie den Mittelwert vom Messwert ab und teilen Sie durch die Standardabweichung. Die Schwellen für Anstiege liegen bei 2 und 3. Eine einzelne Messung erklärt die Ursache nicht.|Z-Wert|Kein auffälliger Anstieg. Prüfen Sie bei Verzögerungen weitere Messwerte.|Beobachten Sie die nächsten Messungen und vergleichen Sie die Antwortzeiten.|Starker Anstieg. Prüfen Sie vor Änderungen den Verlauf und die Auswirkungen.
""")
COPY['sla'] = rows("""
Check a ticket deadline|Compare time elapsed with the agreed service window and account for the queue.|Five of eight hours have passed. With 20 tickets waiting, the index is 58. Three hours remain to confirm who owns the next step.|The index adds 60 times the elapsed fraction to the queue length, rounded and capped at 99. It is a planning rule. It does not predict a probability or send an alert. Use the service clock defined in the agreement.|Priority index|Low. Confirm the next review time.|Medium. Check progress with the assignee.|High. Review escalation with the service lead.|Service window reached. Check the recorded completion time.|Hours remaining
Confira o prazo de um chamado|Compare o tempo decorrido com o prazo de atendimento e considere a fila.|Já passaram cinco das oito horas previstas. Com 20 chamados na fila, o índice chega a 58. Restam três horas para confirmar quem assume a próxima etapa.|Multiplique por 60 a fração do prazo consumida e some os chamados na fila. O índice é arredondado e limitado a 99. Ele orienta a triagem, sem estimar probabilidade ou enviar alertas. Use o relógio previsto no contrato.|Índice de prioridade|Baixa. Combine o horário da próxima verificação.|Média. Confirme o andamento com o responsável.|Alta. Revise a necessidade de escalonamento com a liderança.|Prazo atingido. Confira o horário registrado de conclusão.|Horas restantes
Comprueba el plazo de un ticket|Compara el tiempo transcurrido con el plazo acordado y ten en cuenta la cola.|Han pasado cinco de ocho horas. Con 20 tickets en espera, el índice es 58. Quedan tres horas para confirmar quién se encarga del siguiente paso.|Multiplica por 60 la fracción de tiempo consumida y suma los tickets en espera. Redondea el índice con un límite de 99. Sirve para priorizar, sin estimar probabilidades ni enviar alertas. Usa el horario del contrato.|Índice de prioridad|Baja. Acuerda la próxima revisión.|Media. Confirma el avance con la persona responsable.|Alta. Revisa la necesidad de escalar el caso con el responsable del servicio.|Plazo alcanzado. Comprueba la hora de cierre registrada.|Horas restantes
Vérifier le délai d’un ticket|Comparez le temps écoulé au délai convenu en tenant compte de la file d’attente.|Cinq des huit heures se sont écoulées. Avec 20 tickets en attente, l’indice atteint 58. Il reste trois heures pour confirmer qui prend la suite.|Multipliez par 60 la fraction du délai écoulée et ajoutez le nombre de tickets en attente. L’indice arrondi est plafonné à 99. Il aide au tri sans estimer de probabilité ni envoyer d’alerte. Respectez les horaires du contrat.|Indice de priorité|Faible. Fixez la prochaine vérification.|Moyenne. Vérifiez l’avancement avec la personne chargée du ticket.|Élevée. Examinez le besoin d’escalade avec le responsable du service.|Délai atteint. Vérifiez l’heure de clôture enregistrée.|Heures restantes
Ticketfrist prüfen|Vergleichen Sie die bisherige Bearbeitungszeit mit der vereinbarten Frist und berücksichtigen Sie die Warteschlange.|Fünf von acht Stunden sind vergangen. Bei 20 wartenden Tickets liegt der Index bei 58. Drei Stunden bleiben, um den nächsten Schritt zu klären.|Multiplizieren Sie den verstrichenen Zeitanteil mit 60 und addieren Sie die Zahl der wartenden Tickets. Der gerundete Index ist auf 99 begrenzt. Er dient zur Planung, berechnet keine Wahrscheinlichkeit und versendet keine Warnungen. Beachten Sie die vereinbarten Servicezeiten.|Prioritätsindex|Niedrig. Nächsten Prüftermin festlegen.|Mittel. Fortschritt mit der zuständigen Person klären.|Hoch. Eskalation mit der Serviceleitung prüfen.|Frist erreicht. Erfasste Abschlusszeit prüfen.|Verbleibende Stunden
""")
COPY['capacity'] = rows("""
Plan infrastructure growth|Estimate virtual machines, storage and bandwidth for the next five years.|Starting with 50 VMs, 20 TB and 10 Gbit/s at 25% growth, year three needs about 98 VMs, 44 TB and 17 Gbit/s.|Annual growth compounds at the entered rate for VMs, 1.2 times that rate for storage and 0.8 times for bandwidth. Values round to whole units. Year zero is today.|Projected demand|Compare the last row with actual capacity limits and procurement lead times. The table shows demand, not utilization.
Planeje o crescimento da infraestrutura|Estime máquinas virtuais, armazenamento e banda para os próximos cinco anos.|Partindo de 50 máquinas virtuais, 20 TB e 10 Gbit/s, com crescimento de 25%, o terceiro ano exige cerca de 98 máquinas, 44 TB e 17 Gbit/s.|O crescimento anual é composto. A taxa informada vale para máquinas virtuais. Para armazenamento, usamos 1,2 vez essa taxa e, para banda, 0,8 vez. Arredondamos para unidades inteiras. O ano zero representa hoje.|Demanda projetada|Compare a última linha com os limites instalados e o prazo de compra. A tabela mostra a demanda, sem medir a utilização.
Planifica el crecimiento de la infraestructura|Estima máquinas virtuales, almacenamiento y ancho de banda para los próximos cinco años.|Con 50 máquinas virtuales, 20 TB, 10 Gbit/s y un crecimiento del 25 %, el tercer año requiere unas 98 máquinas, 44 TB y 17 Gbit/s.|El crecimiento anual es compuesto. La tasa indicada se aplica a las máquinas virtuales. Se multiplica por 1,2 para almacenamiento y por 0,8 para ancho de banda. Se redondea a unidades enteras. El año cero corresponde a hoy.|Demanda prevista|Compara la última fila con la capacidad instalada y los plazos de compra. La tabla muestra demanda, sin medir la utilización.
Planifier la capacité informatique|Estimez les besoins en machines virtuelles, en stockage et en bande passante sur cinq ans.|Avec 50 machines virtuelles, 20 To, 10 Gbit/s et 25 % de croissance, il faut environ 98 machines, 44 To et 17 Gbit/s la troisième année.|La croissance annuelle est composée. Le taux saisi vaut pour les machines virtuelles. Il est multiplié par 1,2 pour le stockage et par 0,8 pour la bande passante. Les valeurs sont arrondies à l’unité. L’année zéro représente le présent.|Demande prévue|Comparez la dernière ligne aux capacités installées et aux délais d’achat. Le tableau estime la demande sans mesurer le taux d’utilisation.
IT-Kapazität planen|Schätzen Sie den Bedarf an virtuellen Maschinen, Speicher und Bandbreite für die nächsten fünf Jahre.|Bei 50 virtuellen Maschinen, 20 TB, 10 Gbit/s und 25 % Wachstum ergibt sich für Jahr drei ein Bedarf von rund 98 Maschinen, 44 TB und 17 Gbit/s.|Die Wachstumsrate gilt jährlich für virtuelle Maschinen. Für Speicher gilt das 1,2-Fache und für Bandbreite das 0,8-Fache der Rate. Jedes Jahr baut auf dem Vorjahr auf. Angezeigt werden ganze Einheiten. Jahr null steht für heute.|Prognostizierter Bedarf|Vergleichen Sie die letzte Zeile mit den Kapazitätsgrenzen und Lieferzeiten. Die Tabelle zeigt den Bedarf, keine gemessene Auslastung.
""")
COPY['carbon'] = rows("""
Estimate page emissions|Compare two page sizes at the same traffic level.|At 100,000 views, reducing a page from 2.4 to 1.2 MB halves this monthly estimate from 45.8 to 22.9 kg CO₂.|This scenario uses 1,024 MB per GB, 0.442 kWh per GB and 442 g CO₂ per kWh. Actual electricity use and generation mix vary. Use this for comparisons only.|Estimated CO₂|g per view|kg per month
Estime as emissões de uma página|Compare dois tamanhos de página com o mesmo volume de acessos.|Com 100 mil acessos, reduzir a página de 2,4 para 1,2 MB diminui a estimativa mensal de 45,8 para 22,9 kg de CO₂.|O cenário usa 1.024 MB por GB, 0,442 kWh por GB e 442 g de CO₂ por kWh. O consumo real e a matriz elétrica variam. Use o resultado apenas para comparação.|CO₂ estimado|g por acesso|kg por mês
Estima las emisiones de una página|Compara dos tamaños de página con el mismo tráfico.|Con 100.000 visitas, reducir la página de 2,4 a 1,2 MB reduce la estimación mensual de 45,8 a 22,9 kg de CO₂.|El escenario usa 1.024 MB por GB, 0,442 kWh por GB y 442 g de CO₂ por kWh. El consumo real y la mezcla eléctrica varían. Úsalo solo para comparar.|CO₂ estimado|g por visita|kg al mes
Estimer les émissions d’une page|Comparez deux tailles de page à trafic égal.|Pour 100 000 vues, passer de 2,4 à 1,2 Mo réduit l’estimation mensuelle de 45,8 à 22,9 kg de CO₂.|Ce scénario suppose 1 024 Mo par Go, 0,442 kWh par Go et 442 g de CO₂ par kWh. La consommation et le mix électrique varient. Utilisez ces valeurs à titre comparatif.|CO₂ estimé|g par vue|kg par mois
Emissionen pro Seite schätzen|Vergleichen Sie zwei Seitengrößen bei gleicher Zahl von Aufrufen.|Bei 100.000 Aufrufen senkt eine Reduzierung von 2,4 auf 1,2 MB die monatliche Schätzung von 45,8 auf 22,9 kg CO₂.|Annahmen sind 1.024 MB pro GB, 0,442 kWh pro GB und 442 g CO₂ pro kWh. Stromverbrauch und Strommix variieren. Verwenden Sie die Werte nur für Vergleiche.|Geschätztes CO₂|g pro Aufruf|kg pro Monat
""")
COPY['context'] = rows("""
Plan a context window|Divide the token limit between instructions, references, conversation, tools and the reply.|With 24,000 tokens allocated, a 32,000-token window leaves 8,000 free. A 16,000-token window would be 8,000 short.|Enter the limit of your deployment. We add all five allocations, including the reply. Verify the actual count with your model’s tokenizer.|Allocated tokens|Tokens left|Tokens over limit|Trim repeated references or history before reducing the reply allowance.
Planeje a janela de contexto|Distribua o limite de tokens entre instruções, referências, conversa, ferramentas e resposta.|Com 24 mil tokens alocados, uma janela de 32 mil deixa 8 mil livres. Em uma janela de 16 mil, faltariam 8 mil.|Informe o limite do ambiente em uso. Somamos as cinco parcelas, incluindo a resposta. Confira a contagem real com o tokenizador do modelo.|Tokens alocados|Tokens livres|Tokens acima do limite|Remova referências repetidas ou parte do histórico antes de reduzir a reserva para resposta.
Planifica la ventana de contexto|Reparte el límite de tokens entre instrucciones, referencias, conversación, herramientas y respuesta.|Con 24.000 tokens asignados, una ventana de 32.000 deja 8.000 libres. En una de 16.000 faltarían 8.000.|Usa el límite de tu entorno. Sumamos las cinco partidas, incluida la respuesta. Comprueba el recuento con el tokenizador de tu modelo.|Tokens asignados|Tokens libres|Tokens de exceso|Elimina referencias repetidas o parte del historial antes de reducir la reserva para la respuesta.
Répartir la fenêtre de contexte|Répartissez les jetons entre consignes, références, conversation, outils et réponse.|Avec 24 000 jetons alloués, une fenêtre de 32 000 en laisse 8 000 libres. Avec 16 000, il en manquerait 8 000.|Indiquez la limite de votre environnement. Les cinq postes incluent la réponse. Vérifiez le décompte avec le logiciel de segmentation du modèle.|Jetons alloués|Jetons libres|Jetons en trop|Éliminez les références en double ou réduisez l’historique avant de limiter la réponse.
Kontextfenster planen|Verteilen Sie das Tokenlimit auf Anweisungen, Quellen, Verlauf, Werkzeuge und Antwort.|Bei 24.000 verplanten Tokens bleiben in einem Fenster von 32.000 noch 8.000 frei. Bei 16.000 fehlen 8.000.|Geben Sie das Limit Ihrer Umgebung an. Die Summe umfasst alle fünf Posten einschließlich der Antwort. Prüfen Sie die genaue Anzahl mit dem Tokenizer Ihres Modells.|Verplante Tokens|Freie Tokens|Überzählige Tokens|Kürzen Sie doppelte Quellen oder den Verlauf, bevor Sie die Antwortreserve reduzieren.
""")
COPY['health'] = rows("""
Review your IT support|Answer ten questions to identify gaps in coverage and ownership.|A backup can complete without anyone testing recovery. Try the example and find the missing restore test in the list.|The weighted average uses the selected points. Below 35 needs priority attention, 35–64 needs review and 65 or more suggests stronger coverage. Check individual gaps even with a high score. This is a planning exercise.|Support index|Priority review|Needs review|Stronger coverage|Review these areas first|No answer scored 40 or less. Verify the evidence behind each one.
Avalie o suporte de TI|Responda a dez perguntas para identificar lacunas de cobertura e responsabilidade.|Um backup pode terminar sem que ninguém teste a recuperação. Carregue o exemplo e localize a falta do teste de restauração na lista.|O índice é a média ponderada dos pontos escolhidos. Abaixo de 35, priorize a revisão. De 35 a 64, confira as lacunas. A partir de 65, a cobertura tende a ser maior. Mesmo com índice alto, examine cada pendência. Use como apoio ao planejamento.|Índice de suporte|Revisão prioritária|Revisão necessária|Maior cobertura|Revise primeiro estes pontos|Nenhuma resposta ficou em 40 pontos ou menos. Confirme as evidências de cada uma.
Evalúa el soporte de TI|Responde diez preguntas para identificar lagunas de cobertura y responsabilidad.|Una copia puede completarse sin que nadie pruebe la recuperación. Carga el ejemplo y localiza la prueba pendiente en la lista.|El índice es la media ponderada de los puntos elegidos. Por debajo de 35, prioriza la revisión. De 35 a 64, revisa las carencias. Desde 65, la cobertura parece mayor. Examina cada carencia incluso con una puntuación alta. Úsalo para planificar.|Índice de soporte|Revisión prioritaria|Revisión necesaria|Mayor cobertura|Revisa primero estos puntos|Ninguna respuesta obtuvo 40 puntos o menos. Comprueba las evidencias.
Évaluer le support informatique|Répondez à dix questions pour repérer les lacunes de couverture et de responsabilité.|Une sauvegarde peut réussir sans test de restauration. Chargez l’exemple et repérez ce test manquant dans la liste.|L’indice est la moyenne pondérée des points choisis. En dessous de 35, la revue est prioritaire. De 35 à 64, vérifiez les lacunes. Dès 65, la couverture paraît plus solide. Examinez chaque lacune même si l’indice est élevé. Cet exercice aide à planifier.|Indice de support|Revue prioritaire|À revoir|Couverture plus solide|Points à revoir en priorité|Aucune réponse ne vaut 40 points ou moins. Vérifiez les justificatifs.
IT-Support prüfen|Beantworten Sie zehn Fragen zu Abdeckung und Zuständigkeiten.|Eine Sicherung kann auch ohne Wiederherstellungstest gelingen. Laden Sie das Beispiel und suchen Sie den fehlenden Test in der Liste.|Der Index ist der gewichtete Mittelwert der gewählten Punkte. Unter 35 ist eine vorrangige Prüfung nötig, von 35 bis 64 eine Überprüfung. Ab 65 ist die Abdeckung tendenziell besser. Prüfen Sie einzelne Lücken auch bei hohem Wert. Der Index dient der Planung.|Supportindex|Vorrangig prüfen|Überprüfung nötig|Bessere Abdeckung|Diese Bereiche zuerst prüfen|Alle Antworten haben mehr als 40 Punkte. Prüfen Sie die Belege.
""")
LABELS = {}
LABELS['cpu'] = rows("""
Average CPU (%)|Current CPU (%)|Standard deviation (percentage points)
CPU média (%)|CPU atual (%)|Desvio padrão (pontos percentuais)
CPU media (%)|CPU actual (%)|Desviación típica (puntos porcentuales)
Charge moyenne (%)|Charge actuelle (%)|Écart type (points de pourcentage)
CPU-Mittelwert (%)|Aktuelle CPU-Last (%)|Standardabweichung (Prozentpunkte)
""")
LABELS['sla'] = rows("""
Agreed time (h)|Elapsed time (h)|Tickets waiting
Prazo acordado (h)|Tempo decorrido (h)|Chamados na fila
Plazo acordado (h)|Tiempo transcurrido (h)|Tickets en espera
Délai convenu (h)|Temps écoulé (h)|Tickets en attente
Vereinbarte Frist (h)|Verstrichene Zeit (h)|Wartende Tickets
""")
LABELS['capacity'] = rows("""
Virtual machines|Storage (TB)|Bandwidth (Gbit/s)|Annual growth (%)|Years|VMs|TB
Máquinas virtuais|Armazenamento (TB)|Banda (Gbit/s)|Crescimento anual (%)|Anos|VMs|TB
Máquinas virtuales|Almacenamiento (TB)|Ancho de banda (Gbit/s)|Crecimiento anual (%)|Años|MV|TB
Machines virtuelles|Stockage (To)|Débit (Gbit/s)|Croissance annuelle (%)|Années|MV|To
Virtuelle Maschinen|Speicher (TB)|Bandbreite (Gbit/s)|Jährliches Wachstum (%)|Jahre|VMs|TB
""")
LABELS['carbon'] = rows("""
Transfer per view (MB)|Monthly views
Transferência por acesso (MB)|Acessos mensais
Transferencia por visita (MB)|Visitas al mes
Transfert par vue (Mo)|Vues par mois
Daten je Aufruf (MB)|Monatliche Aufrufe
""")
LABELS['context'] = rows("""
Window (tokens)|Instructions|Retrieved content (RAG)|Conversation history|Tool outputs|Reply reserve
Janela (tokens)|Instruções|Conteúdo recuperado (RAG)|Histórico da conversa|Saídas das ferramentas|Reserva para resposta
Ventana (tokens)|Instrucciones|Contenido recuperado (RAG)|Historial|Salidas de herramientas|Reserva para respuesta
Fenêtre (jetons)|Consignes|Contenu récupéré (RAG)|Historique|Résultats des outils|Réserve pour la réponse
Fenster (Tokens)|Anweisungen|Abgerufene Inhalte (RAG)|Gesprächsverlauf|Werkzeugausgaben|Antwortreserve
""")
# Weight, option scores and parallel question/answer text. The example uses
# the second option for restore testing and the third for all other fields.
QUESTIONS = [
(1, [0,25,55,80], rows("""
IT team size|0–1|2–3|4–10|11+
Pessoas na equipe de TI|0–1|2–3|4–10|11+
Personas en el equipo de TI|0–1|2–3|4–10|11+
Effectif informatique|0–1|2–3|4–10|11+
Größe des IT-Teams|0–1|2–3|4–10|11+
""")),
(1.3, [0,20,45,85], rows("""
Monitoring|None|Partial|No alert owner|24/7 with an alert owner
Monitoramento|Ausente|Parcial|Alertas sem responsável|24 horas com responsável
Supervisión|Ninguna|Parcial|Alertas sin responsable|24 horas con responsable
Supervision|Aucune|Partielle|Alertes sans responsable|24 h/24 avec responsable
Überwachung|Keine|Teilweise|Alarme ohne Zuständigkeit|Rund um die Uhr mit Zuständigkeit
""")),
(1.1, [0,15,40,80], rows("""
System updates|Manual|Occasional|Scheduled|Automated and tested
Atualizações|Manuais|Ocasionais|Programadas|Automatizadas e testadas
Actualizaciones|Manuales|Ocasionales|Programadas|Automatizadas y probadas
Mises à jour|Manuelles|Occasionnelles|Planifiées|Automatisées et testées
Aktualisierungen|Manuell|Gelegentlich|Geplant|Automatisiert und getestet
""")),
(1.2, [0,15,45,80], rows("""
Hardware support|No contract|Expired|One provider|Several with service agreements
Suporte de hardware|Sem contrato|Contrato vencido|Um fornecedor|Vários com SLA
Soporte de hardware|Sin contrato|Contrato vencido|Un proveedor|Varios con SLA
Assistance matérielle|Sans contrat|Contrat expiré|Un prestataire|Plusieurs avec engagements
Hardware-Support|Kein Vertrag|Vertrag abgelaufen|Ein Anbieter|Mehrere Anbieter mit SLA
""")),
(1.3, [0,15,40,65,90], rows("""
Average resolution time|Unknown|24 h or longer|4 to under 24 h|1 to under 4 h|Under 1 h
Tempo médio de resolução|Desconhecido|24 h ou mais|De 4 a menos de 24 h|De 1 a menos de 4 h|Menos de 1 h
Tiempo medio de resolución|Desconocido|24 h o más|De 4 a menos de 24 h|De 1 a menos de 4 h|Menos de 1 h
Délai moyen de résolution|Inconnu|24 h ou plus|De 4 à moins de 24 h|De 1 à moins de 4 h|Moins de 1 h
Mittlere Lösungszeit|Unbekannt|Ab 24 Std.|4 bis unter 24 Std.|1 bis unter 4 Std.|Unter 1 Std.
""")),
(1.4, [0,20,50,85], rows("""
Recovery|No backup|Restore never tested|Occasional restore test|Regular restore tests
Recuperação|Sem backup|Restauração nunca testada|Teste ocasional|Testes regulares
Recuperación|Sin copias|Restauración sin probar|Pruebas ocasionales|Pruebas periódicas
Récupération|Sans sauvegarde|Restauration jamais testée|Tests occasionnels|Tests réguliers
Wiederherstellung|Keine Sicherung|Nie getestet|Gelegentlich getestet|Regelmäßig getestet
""")),
(1.3, [0,20,50,85], rows("""
After-hours escalation|None|Unclear procedure|Limited hours|24/7 with a defined response time
Escalonamento fora do expediente|Inexistente|Procedimento indefinido|Horários limitados|24 horas com prazo definido
Escalado fuera de horario|Ninguno|Procedimiento indefinido|Horario limitado|24 horas con plazo definido
Escalade hors horaires|Aucune|Procédure floue|Horaires limités|24 h/24 avec délai défini
Eskalation nach Dienstschluss|Keine|Unklarer Ablauf|Begrenzte Zeiten|Jederzeit mit Reaktionsfrist
""")),
(.9, [0,25,55,75], rows("""
Recurring incidents|Most|About half|Few|Few, with automation
Incidentes recorrentes|Maioria|Cerca de metade|Poucos|Poucos, com automação
Incidentes recurrentes|Mayoría|Cerca de la mitad|Pocos|Pocos, con automatización
Incidents récurrents|La plupart|Environ la moitié|Peu|Peu, avec automatisation
Wiederkehrende Vorfälle|Die meisten|Etwa die Hälfte|Wenige|Wenige, mit Automatisierung
""")),
(1.1, [0,30,55,80], rows("""
Named IT owner|Nobody|Manager|Engineer|Both
Responsável pela TI|Ninguém|Gestor|Engenheiro|Ambos
Responsable de TI|Nadie|Gerente|Ingeniero|Ambos
Responsabilité informatique|Personne|Responsable de service|Ingénieur|Les deux
IT-Verantwortung|Niemand|Leitung|Technische Fachkraft|Beide
""")),
(1, [0,25,55,80], rows("""
Service model|Ad hoc|Partly outsourced|Managed service|Managed with named engineer and SLA
Modelo de atendimento|Sob demanda|Terceirização parcial|Serviço gerenciado|Gestão com engenheiro e SLA
Modelo de servicio|Bajo demanda|Externalización parcial|Servicio gestionado|Gestión con ingeniero y SLA
Modèle de service|À la demande|Sous-traitance partielle|Infogérance|Infogérance avec ingénieur et SLA
Servicemodell|Nach Bedarf|Teilweise ausgelagert|Betreuter Dienst|Betreuung mit Fachkraft und SLA
"""))]
