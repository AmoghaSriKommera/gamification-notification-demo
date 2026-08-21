// ============================================================
// FIREBASE SDK
// ============================================================

importScripts(
  "https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js"
);

importScripts(
  "https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging-compat.js"
);


// ============================================================
// FIREBASE CONFIG
// ============================================================
//
// IMPORTANT:
// This file is executed directly by the browser as a
// Service Worker.
//
// Therefore it cannot read your Python .env file.
//
// Firebase Web configuration values are public client-side
// configuration and are okay here.
//
// ============================================================

const firebaseConfig = {

  apiKey:
    "YOUR_FIREBASE_API_KEY",

  authDomain:
    "YOUR_PROJECT.firebaseapp.com",

  projectId:
    "YOUR_PROJECT_ID",

  storageBucket:
    "YOUR_STORAGE_BUCKET",

  messagingSenderId:
    "YOUR_MESSAGING_SENDER_ID",

  appId:
    "YOUR_FIREBASE_APP_ID",

  measurementId:
    "YOUR_MEASUREMENT_ID"

};


// ============================================================
// INITIALIZE FIREBASE
// ============================================================

firebase.initializeApp(
  firebaseConfig
);


// ============================================================
// FIREBASE MESSAGING
// ============================================================

const messaging =
  firebase.messaging();


// ============================================================
// BACKGROUND PUSH MESSAGE
// ============================================================

messaging.onBackgroundMessage(
  (payload) => {

    console.log(
      "🔥 BACKGROUND PUSH RECEIVED:",
      payload
    );


    const title =

      payload.notification?.title ||

      payload.data?.title ||

      "Gamification Update";


    const body =

      payload.notification?.body ||

      payload.data?.body ||

      "You have a new notification!";


    self.registration.showNotification(

      title,

      {

        body:
          body,

        icon:
          "/frontend/favicon.ico",

        badge:
          "/frontend/favicon.ico",

        tag:
          "gamification-notification"

      }

    );

  }
);