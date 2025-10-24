import React, { useEffect, useState } from 'react';
import { View, Text, Button, ActivityIndicator, StyleSheet } from 'react-native';
import axios from 'axios';

const BACKEND = process.env.BACKEND_URL || "http://localhost:8000";

export default function MatchmakingScreen({ navigation }) {
  const [finding, setFinding] = useState(true);
  const [roomId, setRoomId] = useState(null);

  useEffect(() => {
    // Simple approach: call backend matchmaking REST endpoints (not included above)
    // For demo, we simulate matchmaking by creating a quick room using direct REST call
    (async () => {
      try {
        const token = global.token;
        // Create ephemeral room by hitting /match/make (not implemented in snippet)
        const res = await axios.post(`${BACKEND}/match/enqueue`, {}, { headers: { Authorization: `Bearer ${token}` }});
        // backend responds with room_id when matched; for demo assume it returns {room_id}
        // We'll poll for match status
        const poll = setInterval(async () => {
          const check = await axios.get(`${BACKEND}/match/status`, { headers: { Authorization: `Bearer ${token}` }});
          if (check.data.room_id) {
            clearInterval(poll);
            setRoomId(check.data.room_id);
            navigation.replace('Game', { roomId: check.data.room_id });
          }
        }, 1500);
      } catch (e) {
        alert("Matchmaking failed");
      } finally {
        setFinding(false);
      }
    })();
  }, []);

  return (
    <View style={styles.container}>
      <Text style={styles.text}>Finding a random player…</Text>
      <ActivityIndicator size="large" color="#00ff99" />
      <Button title="Back" onPress={() => navigation.replace('Login')} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex:1, backgroundColor:'#0f1724', alignItems:'center', justifyContent:'center'},
  text: {color:'#fff', fontSize:18, marginBottom:12}
});
