# Setting up DingTalk SSO

DingTalk SSO is available as an Enterprise authentication provider. It uses a
DingTalk internal enterprise application and the hosted DingTalk OAuth login page.

## Create the DingTalk application

1. Open the DingTalk developer console and create an internal enterprise
   application.
2. Grant the application permission to read the signed-in user's personal contact
   information, including their mobile number. Baserow only requests the `openid`
   OAuth scope, but the application must be allowed to call the user contact
   endpoint and read `mobile`.
3. A user's email address is used as the Baserow account identifier when DingTalk
   returns one. Users without an email address can also sign in.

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
- When DingTalk does not return an email address, Baserow derives a stable,
  non-deliverable address ending in `@dingtalk.invalid` from the provider and the
  user's union ID. This lets subsequent logins resolve to the same Baserow account.
- Whether an existing account can use multiple authentication providers is
  controlled by `BASEROW_ALLOW_MULTIPLE_SSO_PROVIDERS_FOR_SAME_ACCOUNT`.
- When DingTalk returns a non-empty mobile number, Baserow stores it in the user's
  private account profile. Later DingTalk logins refresh it; an omitted mobile
  number does not clear the existing value.
- Baserow does not store DingTalk access tokens, refresh tokens, union IDs, or
  avatars.

If DingTalk returns a non-empty but invalid email address, Baserow rejects the
login. If both the email address and union ID are missing, Baserow also rejects the
login because it cannot generate a stable account identifier.

For protocol details, see the DingTalk documentation for
[obtaining a user token](https://open.dingtalk.com/document/orgapp/obtain-user-token)
and
[retrieving user information](https://open.dingtalk.com/document/orgapp/dingtalk-retrieve-user-information).
