// Reads a command a word at a time. Shared by the command readers.
#pragma once
#include <string.h>

// Is this the next word? If so, step past it and any spaces after it.
inline bool takeWord(const char *&at, const char *word) {
  size_t n = strlen(word);
  if (strncmp(at, word, n) != 0 || (at[n] != ' ' && at[n] != 0)) return false;
  at += n;
  while (*at == ' ') at++;
  return true;
}
