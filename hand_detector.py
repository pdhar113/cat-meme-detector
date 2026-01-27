import cv2
import mediapipe as mp


class HandDetector:
    def __init__(self, history_size: int = 5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.pointing_history = []
        self.hands_up_history = []
        self.history_size = history_size

    @staticmethod
    def _distance(a, b) -> float:
        return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5

    def detect_pointing_gesture(self, frame) -> bool:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        pointing_detected = False

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                lm = hand_landmarks.landmark

                idx_tip = lm[8]
                idx_pip = lm[6]
                idx_mcp = lm[5]
                mid_tip = lm[12]
                mid_mcp = lm[9]
                ring_tip = lm[16]
                ring_mcp = lm[13]
                pinky_tip = lm[20]
                pinky_mcp = lm[17]

                idx_len = self._distance(idx_tip, idx_mcp)
                mid_len = self._distance(mid_tip, mid_mcp)
                ring_len = self._distance(ring_tip, ring_mcp)
                pinky_len = self._distance(pinky_tip, pinky_mcp)

                index_vertical = idx_tip.y < idx_pip.y
                other_max = max(mid_len, ring_len, pinky_len)
                extension_ok = idx_len > max(0.01, other_max * 1.03)

                margin = 0.015
                index_highest = (
                    idx_tip.y < mid_tip.y - margin
                    and idx_tip.y < ring_tip.y - margin
                    and idx_tip.y < pinky_tip.y - margin
                )

                other_fingers_down = (
                    mid_tip.y > idx_tip.y + margin
                    and ring_tip.y > idx_tip.y + margin
                    and pinky_tip.y > idx_tip.y + margin
                )

                if (index_vertical and index_highest) or (
                    extension_ok and index_highest and other_fingers_down
                ):
                    pointing_detected = True
                    break

        self.pointing_history.append(pointing_detected)
        if len(self.pointing_history) > 3:
            self.pointing_history.pop(0)

        # majority vote
        pointing_detected = sum(self.pointing_history) > len(self.pointing_history) / 2

        return pointing_detected

    def detect_both_hands_up(self, frame) -> bool:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        hands_up_detected = False

        if results.multi_hand_landmarks and len(results.multi_hand_landmarks) == 2:
            hands_data = []

            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = hand_landmarks.landmark

                wrist = landmarks[0]
                middle_finger_tip = landmarks[12]

                hand_raised = middle_finger_tip.y < wrist.y - 0.1
                hand_high = middle_finger_tip.y < 0.4

                hands_data.append(hand_raised and hand_high)

            hands_up_detected = len(hands_data) == 2 and all(hands_data)

        self.hands_up_history.append(hands_up_detected)
        if len(self.hands_up_history) > self.history_size:
            self.hands_up_history.pop(0)

        # majority vote
        hands_up_detected = sum(self.hands_up_history) > len(self.hands_up_history) / 2

        return hands_up_detected
