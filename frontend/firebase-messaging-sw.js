// ============================================================
// FIREBASE SDK
// ============================================================

importScripts(
  "https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js"
);

importScripts(
  "https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging-compat.js"
);



const firebaseConfig = {
  apiKey: "AIzaSyBIWo5THt1IAY4iS36FNZFbnYWD1Z9vFtU",
  authDomain: "ai-launchpad-demo.firebaseapp.com",
  projectId: "ai-launchpad-demo",
  storageBucket: "ai-launchpad-demo.firebasestorage.app",
  messagingSenderId: "1025929490010",
  appId: "1:1025929490010:web:cd184ddd891e32171d7263",
  measurementId: "G-VXNS92HKD2"
}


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