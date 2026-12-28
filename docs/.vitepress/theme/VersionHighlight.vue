<script setup lang="ts">
import highlight from '../generated/version-highlights.json'
</script>

<template>
  <div class="version-highlights">
    <h3>v{{ highlight.version }} Highlights</h3>
    <ul>
      <li v-for="item in highlight.highlights" :key="item">{{ item }}</li>
    </ul>
    <a :href="highlight.link">View more →</a>
  </div>
</template>
