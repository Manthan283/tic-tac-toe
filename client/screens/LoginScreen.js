import React, { useState } from 'react';
import { View, TextInput, Button, Text, StyleSheet } from 'react-native';
import { signup } from '../services/api';

export default function LoginScreen({ navigation }) {
  const [nickname, setNickname] = useState('');
  const [loading, setLoading] = useState(false);

  async function onPress() {
    setLoading(true);
    try {
      const data = await signup(nickname);
      // store token in-memory for demo; use secure storage in real app
      global.token = data.access_token;
      navigation.replace('Matchmaking');
    } catch (e) {
      alert("Sign up failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Tic-Tac-Toe</Text>
      <TextInput placeholder="Nickname" value={nickname} onChangeText={setNickname} style={styles.input} />
      <Button title="Play" onPress={onPress} disabled={loading || !nickname} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex:1, backgroundColor:'#0f1724', alignItems:'center', justifyContent:'center', padding:20},
  title: {fontSize:32, color:'#fff', marginBottom:20},
  input: {width:'100%', padding:12, backgroundColor:'#111827', color:'#fff', marginBottom:12, borderRadius:8}
});
