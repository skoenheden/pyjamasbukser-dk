# Agentregler for pyjamasbukser.dk

1. Oplysningen om at Boom Butik driver sitet (ved produktkortet, under sammenligningstabellen, i footeren og på `/om`) må ikke fjernes (markedsføringslovens regler om skjult reklame).
2. `content/brands.json`: kun verificerede tal, ellers `"ikke oplyst"`.
3. Copy: ingen lange tankestreger i copy, aldrig `"fri retur"` (skriv `"100 dages returret"`), ingen opdigtede tal.
4. Schema: brug ALDRIG `Product`-, `Review`- eller `aggregateRating`-schema. Sitet er en sammenligning, og ratings fra boombutik.dk må ikke markeres her (Googles regler mod at samle anmeldelser fra andre websites). Search Console-advarsler om manglende `"review"`/`"aggregateRating"` løses ved at undgå `Product`-schema, ikke ved at tilføje ratings.
5. Byg og tjek før push: `python3 build.py` bygger til `docs/`, og `python3 build.py --check` validerer kun.
