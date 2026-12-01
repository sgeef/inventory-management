<script setup>
import { computed } from "vue";

// Text alternative for a chart: a visually hidden summary (use its id with
// aria-labelledby on the chart's role="img" element) plus a data table.
const props = defineProps({
  id: { type: String, required: true },
  caption: { type: String, required: true },
  headers: { type: Array, required: true },
  rows: { type: Array, default: () => [] },
});

const summary = computed(() => {
  const body = props.rows
    .map((row) => {
      const values = props.headers.slice(1).map((h, i) => `${h} ${row[i + 1]}`);
      return `${row[0]}: ${values.join(", ")}`;
    })
    .join("; ");
  return body ? `${props.caption}. ${body}` : props.caption;
});
</script>

<template>
  <div class="sr-only">
    <span :id="id">{{ summary }}</span>
    <table>
      <caption>
        {{
          caption
        }}
      </caption>
      <thead>
        <tr>
          <th v-for="h in headers" :key="h" scope="col">{{ h }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row[0]">
          <th scope="row">{{ row[0] }}</th>
          <td v-for="(cell, i) in row.slice(1)" :key="headers[i + 1]">
            {{ cell }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
