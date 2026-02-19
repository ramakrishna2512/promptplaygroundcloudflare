export default {
  async fetch(request, env) {
    const { messages, temperature, model } = await request.json();

    const result = await env.AI.run(
      model || "@cf/meta/llama-3-8b-instruct",
      {
        messages,
        temperature: temperature ?? 0.7,
      }
    );

    return new Response(result.response, {
      headers: { "Content-Type": "text/plain" },
    });
  },
};
