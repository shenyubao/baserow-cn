# Setting up DingTalk SSO

DingTalk SSO is available as an Enterprise authentication provider. It uses a
DingTalk internal enterprise application and the hosted DingTalk OAuth login page.

## Create the DingTalk application

1. Open the DingTalk developer console and create an internal enterprise
   application.
2. Grant the application permission to read the signed-in user's personal contact
   information. Baserow only requests the `openid` OAuth scope, but the application
   must be allowed to call the user contact endpoint.
3. Make sure every user who will sign in has a valid email address in their DingTalk
   profile. Baserow requires an email address as the unique account identifier.

## Configure Baserow

1. Sign in to Baserow as an instance administrator.
2. Open **Admin > Authentication Providers** and add a **DingTalk** provider.
3. Enter a provider name, the DingTalk application **AppKey** as the client ID, and
   the **AppSecret** as the secret.
4. Copy the callback URL displayed by Baserow and add it to the DingTalk
   application's **Development configuration > Security settings > Redirect URL**.
   The configured URL must match Baserow's public callback URL exactly.
5. Save and enable the provider.

The Baserow login page will now show a DingTalk button. Users are redirected to
DingTalk to approve access and are returned to Baserow after authentication.

## Account behavior

- New users are created only when sign-up is enabled in Baserow.
- Existing accounts are matched by email.
- Whether an existing account can use multiple authentication providers is
  controlled by `BASEROW_ALLOW_MULTIPLE_SSO_PROVIDERS_FOR_SAME_ACCOUNT`.
- Baserow does not store DingTalk access tokens, refresh tokens, mobile numbers,
  union IDs, or avatars.

If DingTalk does not return a valid email address, Baserow rejects the login and asks
the user to update their DingTalk profile or contact an administrator.

For protocol details, see the DingTalk documentation for
[obtaining a user token](https://open.dingtalk.com/document/orgapp/obtain-user-token)
and
[retrieving user information](https://open.dingtalk.com/document/orgapp/dingtalk-retrieve-user-information).
