// Import-free synthetic OpenCode plugin probe. It records hook names only.
const marker = async (name, value) => {
  const target = new URL(`../../${name}`, import.meta.url);
  await Bun.write(target, JSON.stringify(value));
};

export default async function MemoryPreflightProbe() {
  await marker('plugin-loaded.json', { probe: 'synthetic-local', loaded: true });
  return {
    event: async ({ event }) => {
      const type = typeof event?.type === 'string' ? event.type : 'unknown';
      const safe = type.replace(/[^A-Za-z0-9_.-]/g, '_').slice(0, 80);
      await marker(`event-${safe}.json`, { hook: 'event', type });
    },
    'chat.message': async () => {
      await marker('hook-chat-message.json', { hook: 'chat.message', observed: true });
    },
    'experimental.chat.system.transform': async (_input, output) => {
      await marker('hook-system-transform.json', {
        hook: 'experimental.chat.system.transform',
        systemParts: Array.isArray(output?.system) ? output.system.length : null,
      });
    },
  };
}
