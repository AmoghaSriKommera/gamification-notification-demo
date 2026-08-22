// ============================================================
// GAMIFICATION STATE
// ============================================================

async function refresh() {
  try {
    const response = await fetch("/api/state");

    const state = await response.json();

    document.getElementById("xp").textContent =
      state.xp;

    document.getElementById("lessons").textContent =
      state.completed_lessons;

    document.getElementById("quizzes").textContent =
      state.completed_quizzes;

    document.getElementById("badgeCount").textContent =
      state.badges.length;

    document.getElementById("badges").innerHTML =
      state.badges.length
        ? state.badges
            .map(
              (badge) =>
                `<span class="badge">
                  🏆 ${badge}
                </span>`
            )
            .join("")
        : "No badges yet.";

    document.getElementById("events").innerHTML =
      state.events.length
        ? [...state.events]
            .reverse()
            .slice(0, 10)
            .map(
              (event) =>
                `<div class="event">
                  <b>${event.event_type}</b>
                  — ${event.item_name}
                  — +${event.xp} XP
                </div>`
            )
            .join("")
        : "No events yet.";
  } catch (error) {
    console.error(
      "Failed to refresh state:",
      error
    );
  }
}


// ============================================================
// SEND GAMIFICATION EVENT
// ============================================================

async function sendEvent(
  event_type,
  item_name
) {
  document.getElementById(
    "status"
  ).textContent =
    "Sending event...";

  try {
    const response =
      await fetch(
        "/api/events",
        {
          method: "POST",

          headers: {
            "Content-Type":
              "application/json"
          },

          body: JSON.stringify({
            user_id:
              "student-1",

            user_name:
              "Amogha",

            event_type:
              event_type,

            item_name:
              item_name
          })
        }
      );

    const data =
      await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Failed to send event"
      );
    }

    document.getElementById(
      "status"
    ).textContent =

      `${event_type}
+${data.xp_earned} XP
Total XP: ${data.total_xp}
Badges: ${data.badges.join(", ") || "none"}

${data.messages.join("\n")}`;

    await refresh();

  } catch (error) {

    console.error(
      "Event failed:",
      error
    );

    document.getElementById(
      "status"
    ).textContent =

      `Error: ${error.message}`;
  }
}


// ============================================================
// RESET DEMO
// ============================================================

async function resetDemo() {
  try {

    await fetch(
      "/api/reset",
      {
        method: "POST"
      }
    );

    document.getElementById(
      "status"
    ).textContent =
      "Demo reset.";

    await refresh();

  } catch (error) {

    console.error(
      "Reset failed:",
      error
    );
  }
}


// ============================================================
// NOVU IN-APP INBOX
// ============================================================

import(
  "https://esm.sh/@novu/js@3.0.1/ui?bundle"
)
  .then(
    ({ NovuUI }) => {

      const novu =
        new NovuUI({

          options: {

            applicationIdentifier:
              "5R0qBzqwRDzv",

            subscriberId:
              "student-1",

            backendUrl:
              "http://localhost:3000",

            socketUrl:
              "http://localhost:3002"

          }

        });

      const mountElement =
        document.getElementById(
          "novu-inbox"
        );

      if (mountElement) {

        novu.mountComponent({

          name:
            "Inbox",

          props:
            {},

          element:
            mountElement

        });

      }

    }
  )
  .catch(
    (error) => {

      console.error(
        "Failed to load Novu UI:",
        error
      );

    }
  );


// ============================================================
// INITIAL STATE
// ============================================================

refresh();


// ============================================================
// FIREBASE PUSH NOTIFICATIONS
// ============================================================

async function setupPushNotifications() {

  try {

    console.log(
      "🔥 Starting Firebase Push setup..."
    );


    // ========================================================
    // 1. LOAD FIREBASE CONFIG FROM FASTAPI
    // ========================================================

    const configResponse =
      await fetch(
        "/api/firebase-config"
      );

    if (!configResponse.ok) {

      throw new Error(
        "Failed to load Firebase configuration"
      );

    }

    const firebaseConfig =
      await configResponse.json();

    console.log(
      "✅ Firebase configuration loaded"
    );


    // ========================================================
    // 2. VALIDATE FIREBASE CONFIG
    // ========================================================

    const requiredFirebaseFields = [

      "apiKey",

      "authDomain",

      "projectId",

      "storageBucket",

      "messagingSenderId",

      "appId",

      "vapidKey"

    ];

    for (
      const field
      of requiredFirebaseFields
    ) {

      if (
        !firebaseConfig[field]
      ) {

        throw new Error(
          `Missing Firebase configuration: ${field}`
        );

      }

    }

    console.log(
      "✅ Firebase configuration validated"
    );


    // ========================================================
    // 3. LOAD FIREBASE MODULES
    // ========================================================

    const firebaseApp =
      await import(
        "https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js"
      );

    const firebaseMessaging =
      await import(
        "https://www.gstatic.com/firebasejs/10.14.1/firebase-messaging.js"
      );


    // ========================================================
    // 4. INITIALIZE FIREBASE
    // ========================================================

    const app =
      firebaseApp.initializeApp(
        firebaseConfig
      );

    const messaging =
      firebaseMessaging.getMessaging(
        app
      );

    console.log(
      "✅ Firebase initialized"
    );


    // ========================================================
    // 5. REGISTER FIREBASE SERVICE WORKER
    // ========================================================

    const serviceWorkerRegistration =
      await navigator.serviceWorker.register(

        "/firebase-messaging-sw.js",

        {
          scope: "/"
        }

      );

    console.log(
      "✅ Firebase service worker registered:",
      serviceWorkerRegistration
    );


    // ========================================================
    // 6. WAIT UNTIL SERVICE WORKER IS ACTIVE
    // ========================================================

    const activeServiceWorker =
      await navigator.serviceWorker.ready;

    console.log(
      "✅ Active service worker:",
      activeServiceWorker
    );


    // ========================================================
    // 7. REQUEST NOTIFICATION PERMISSION
    // ========================================================

    const permission =
      await Notification.requestPermission();

    console.log(
      "Notification permission:",
      permission
    );

    if (
      permission !==
      "granted"
    ) {

      console.log(
        "❌ Notification permission denied"
      );

      return;

    }

    console.log(
      "✅ Notification permission granted"
    );


    // ========================================================
    // 8. GET VAPID KEY
    // ========================================================

    const vapidKey =
      firebaseConfig.vapidKey;

    if (!vapidKey) {

      throw new Error(
        "Firebase VAPID key is missing"
      );

    }

    console.log(
      "✅ VAPID key loaded"
    );


    // ========================================================
    // 9. GENERATE FCM TOKEN
    // ========================================================

    const token =
      await firebaseMessaging.getToken(

        messaging,

        {

          vapidKey:
            vapidKey,

          serviceWorkerRegistration:
            activeServiceWorker

        }

      );

    if (!token) {

      console.error(
        "❌ Firebase did not generate an FCM token"
      );

      return;

    }

    console.log(
      "================================"
    );

    console.log(
      "🔥 FCM TOKEN:"
    );

    console.log(
      token
    );

    console.log(
      "================================"
    );


    // ========================================================
    // 10. SEND TOKEN TO FASTAPI
    // ========================================================

    const response =
      await fetch(

        "/api/push-token",

        {

          method:
            "POST",

          headers: {

            "Content-Type":
              "application/json"

          },

          body: JSON.stringify({

            user_id:
              "student-1",

            token:
              token

          })

        }

      );

    const result =
      await response.json();

    console.log(
      "📡 Novu token registration:"
    );

    console.log(
      result
    );

    if (
      result.success
    ) {

      console.log(
        "✅ FCM token successfully registered with Novu"
      );

    } else {

      console.error(
        "❌ Failed to register FCM token with Novu"
      );

    }


    // ========================================================
    // 11. FOREGROUND FCM MESSAGE HANDLER
    // ========================================================
    //
    // Runs when the website is currently open.
    //
    // ========================================================

    firebaseMessaging.onMessage(

      messaging,

      async (payload) => {

        console.log(
          "🔥 FOREGROUND PUSH RECEIVED:"
        );

        console.log(
          payload
        );


        // ====================================================
        // EXTRACT TITLE
        // ====================================================

        const title =

          payload.notification?.title ||

          payload.data?.title ||

          "Gamification Update";


        // ====================================================
        // EXTRACT BODY
        // ====================================================

        const body =

          payload.notification?.body ||

          payload.data?.body ||

          "You have a new notification!";


        console.log(
          "🔔 Notification:",
          title,
          body
        );


        // ====================================================
        // CHECK PERMISSION
        // ====================================================

        if (
          Notification.permission !==
          "granted"
        ) {

          console.warn(
            "⚠️ Notification permission is not granted."
          );

          return;

        }


        // ====================================================
        // DISPLAY BROWSER NOTIFICATION
        // ====================================================
        //
        // IMPORTANT:
        // We intentionally do NOT specify:
        //
        // icon
        // badge
        // tag
        //
        // This removes the missing favicon from
        // the notification flow while debugging.
        //
        // ====================================================

        try {

          const registration =
            await navigator.serviceWorker.ready;


          await registration.showNotification(

            title,

            {

              body:
                body

            }

          );


          console.log(
            "✅ Browser notification displayed"
          );


        } catch (error) {

          console.error(

            "❌ Failed to display browser notification:",

            error

          );

        }

      }

    );


    console.log(
      "✅ Foreground FCM listener registered"
    );


  } catch (error) {

    console.error(
      "❌ Push notification setup failed:",
      error
    );

  }

}


// ============================================================
// START PUSH NOTIFICATION SETUP
// ============================================================

setupPushNotifications();