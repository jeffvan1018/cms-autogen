'use strict';

module.exports = {
  /**
   * An asynchronous register function that runs before
   * your application is initialized.
   *
   * This gives you an opportunity to extend port/controllers/etc.
   */
  register(/*{ strapi }*/) {},

  /**
   * An asynchronous bootstrap function that runs before
   * your application starts.
   *
   * Use this to set up data, public permissions, or perform other tasks.
   */
  async bootstrap({ strapi }) {
    strapi.log.info('Running custom bootstrap tasks...');

    try {
      // Programmatically allow the "Public" role to perform find, findOne, and update on gallery-item.
      // This is crucial for local zero-config setup, allowing n8n to fetch and update entries out of the box.
      const publicRole = await strapi.query('plugin::users-permissions.role').findOne({
        where: { type: 'public' },
      });

      if (publicRole) {
        strapi.log.info(`Found Public Role with ID: ${publicRole.id}. Programmatically verifying permissions...`);

        const requiredPermissions = [
          { action: 'api::gallery-item.gallery-item.find' },
          { action: 'api::gallery-item.gallery-item.findOne' },
          { action: 'api::gallery-item.gallery-item.update' },
        ];

        for (const perm of requiredPermissions) {
          const exists = await strapi.query('plugin::users-permissions.permission').findOne({
            where: {
              role: publicRole.id,
              action: perm.action,
            },
          });

          if (!exists) {
            strapi.log.info(`Granting public permission: ${perm.action}`);
            await strapi.query('plugin::users-permissions.permission').create({
              data: {
                role: publicRole.id,
                action: perm.action,
              },
            });
          } else {
            strapi.log.debug(`Permission ${perm.action} already exists, skipping.`);
          }
        }
        strapi.log.info('Public role API permissions verified successfully.');
      } else {
        strapi.log.warn('Could not find Public role in users-permissions plugin.');
      }
    } catch (err) {
      strapi.log.error('Failed to set public permissions programmatically during bootstrap:', err);
    }
  },
};
