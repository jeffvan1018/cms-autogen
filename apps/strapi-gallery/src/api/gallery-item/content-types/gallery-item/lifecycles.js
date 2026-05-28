'use strict';

const axios = require('axios');

module.exports = {
  async afterCreate(event) {
    const { result } = event;

    try {
      strapi.log.info(`[Lifecycle afterCreate] Fired for GalleryItem ID ${result.id}`);

      // Query the created item with fully populated image details
      const populatedItem = await strapi.entityService.findOne('api::gallery-item.gallery-item', result.id, {
        populate: { image: true },
      });

      if (!populatedItem || !populatedItem.image) {
        strapi.log.warn(`[Lifecycle afterCreate] No image relation found for GalleryItem ID ${result.id}. Webhook will not fire.`);
        return;
      }

      const webhookUrl = process.env.N8N_WEBHOOK_URL || 'http://n8n:5678/webhook/adjIB86FpyMeAdwT/webhook/image-analysis';
      strapi.log.info(`[Lifecycle afterCreate] Sending webhook payload to n8n: ${webhookUrl}`);

      const payload = {
        id: populatedItem.id,
        title: populatedItem.title,
        image: {
          id: populatedItem.image.id,
          name: populatedItem.image.name,
          alternativeText: populatedItem.image.alternativeText,
          url: populatedItem.image.url,
          mime: populatedItem.image.mime,
          size: populatedItem.image.size,
        }
      };

      // Firing webhook asynchronously to not block the main Strapi thread/response
      axios.post(webhookUrl, payload)
        .then(() => {
          strapi.log.info(`[Lifecycle afterCreate] Webhook to n8n completed successfully for item ${result.id}`);
        })
        .catch((err) => {
          strapi.log.error(`[Lifecycle afterCreate] Failed to send webhook to n8n for item ${result.id}: ${err.message}`);
        });

    } catch (err) {
      strapi.log.error(`[Lifecycle afterCreate] Unexpected error in afterCreate lifecycle hook: ${err.message}`);
    }
  },
};
