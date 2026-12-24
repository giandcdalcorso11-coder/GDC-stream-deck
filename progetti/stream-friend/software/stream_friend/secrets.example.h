// Copia questo file in "secrets.h" (escluso da git) e compila i valori.
#pragma once

#define WIFI_SSID     "nome-rete-2.4GHz"
#define WIFI_PASSWORD "password"

// Indirizzo del server sul PC (stesso del pannello Stream Deck)
#define SERVER_URL    "http://192.168.1.20:8080"
// Se il server usa un token (settings.token in buttons.json)
#define SERVER_TOKEN  ""

// Aggiornamento via Wi-Fi (OTA). Scegli una password tua: il repo e' pubblico.
#define OTA_HOSTNAME  "stream-friend"
#define OTA_PASSWORD  "scegli-una-password"
