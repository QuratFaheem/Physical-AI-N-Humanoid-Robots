# Deploying to Vercel

This guide explains how to deploy the Physical AI and Humanoid Robots book to Vercel.

## Prerequisites

- A GitHub account with the repository containing this project
- A Vercel account

## Steps

1. Push your code to a GitHub repository
2. Go to [Vercel](https://vercel.com/) and sign in
3. Click "New Project" and select your GitHub repository
4. Vercel will automatically detect that this is a Docusaurus project
5. In the configuration settings:
   - Set the Root Directory to `docs`
   - The build command will be detected as `npm run build`
   - The output directory will be `build`
6. Click "Deploy"
7. Your site will be built and deployed automatically

## Configuration Details

The `vercel.json` file in the root of your project handles the deployment configuration for Vercel. The settings ensure:
- The build process runs in the `docs` directory
- The output is correctly served from the `build` directory
- Static assets have proper caching headers

## Environment Variables (Optional)

If your site uses environment variables (for example, for search or analytics), you can add them in the Vercel dashboard under Settings > Environment Variables.

## Custom Domain (Optional)

You can connect a custom domain through the Vercel dashboard in the "Domains" section of your project.

## Automatic Deploys

Vercel will automatically deploy your site when you push to the configured branch (usually main). You can configure this in the Git tab of your project settings.