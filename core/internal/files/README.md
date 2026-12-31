# Lokale Fassung von dux-go/files

Quelle ist das Paket `github.com/duxlabs-dev/dux-go/files` aus der in
`core/go.mod` festgelegten Fassung `v1.6.3-0.20261104145443-699311effba8`
mit der MIT-Lizenz des Moduls. Übernommen sind die Go-Quelldateien ohne
die Tests. `hidden.go`, `entry.go`, `watch.go` und `service.go` weichen ab,
`shared.go` ist neu.

Die Bibliothek ruft den privaten Leser `hiddenNames` auch aus laufenden
Beobachtungen auf. Eine Prüfung im Verteiler schützt diese Aufrufe nicht.
Der geänderte Leser nimmt nur gewöhnliche Dateien und daraus höchstens 1 MiB.
Rohre, Sockets und Geräte bekommen in `entry.go` ihre eigene Art statt jener
ihrer Endung, damit niemand sie als Bild öffnet.
`shared.go` beobachtet einen Ordner unter demselben Pfad beim System nur einmal
und verteilt die Meldungen. Sonst halten hunderte Beobachtungen eines Ordners
alle Anfragen auf. Ein Verweis und sein Ziel haben eigene Beobachtungen.
`watch.go` ordnet viele Änderungen auf einmal ein statt jede einzeln.
Sobald die Bibliothek selbst Sonderdateien auch bei einem Austausch sicher
ausschliesst, die Länge begrenzt und jeden Ordner nur einmal beobachtet, können
die Importe wieder auf die Bibliothek zeigen und die lokale Kopie entfallen.
